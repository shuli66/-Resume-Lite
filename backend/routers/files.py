from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import Response
from typing import List, Optional
from urllib.parse import urlparse
import asyncio
import os, uuid, aiofiles, pathlib

router = APIRouter(prefix="/huajian")

UPLOAD_DIR = pathlib.Path(os.getenv("UPLOAD_DIR", "./static/uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_UPLOAD_PATHS = {
    "avatar",
    "templateBackgroundImg",
    "templatePreview",
    "createTemplate",
    "logo",
}
IMAGE_UPLOAD_PATHS = ALLOWED_UPLOAD_PATHS
MAX_IMAGE_SIZE = 5 * 1024 * 1024
EXPORT_SEMAPHORE = asyncio.Semaphore(1)


def ok(data=None, message="success"):
    return {"status": 200, "message": message, "data": data}


def validate_upload_path(path: str) -> str:
    normalized_path = pathlib.PurePosixPath(path).name
    if normalized_path != path or normalized_path not in ALLOWED_UPLOAD_PATHS:
        raise HTTPException(status_code=400, detail="不支持的上传目录")
    return normalized_path


async def save_upload_file(file: UploadFile, path: str) -> str:
    path = validate_upload_path(path)
    content = await file.read()
    if path in IMAGE_UPLOAD_PATHS:
        if not (file.content_type or "").startswith("image/"):
            raise HTTPException(status_code=400, detail="仅支持图片文件")
        if len(content) > MAX_IMAGE_SIZE:
            raise HTTPException(status_code=400, detail="图片不能大于 5M")

    target_dir = UPLOAD_DIR / path
    target_dir.mkdir(parents=True, exist_ok=True)

    ext = pathlib.Path(file.filename or "").suffix.lower()
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = target_dir / filename
    async with aiofiles.open(dest, "wb") as f:
        await f.write(content)
    return f"/static/uploads/{path}/{filename}"


def build_file_url(request: Request, relative_path: str) -> str:
    base_url = str(request.base_url).rstrip("/")
    return f"{base_url}{relative_path}"


def find_browser_executable() -> Optional[str]:
    candidate_paths = [
        os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for path in candidate_paths:
        if path and os.path.exists(path):
            return path
    return None


async def launch_browser(playwright):
    executable_path = find_browser_executable()
    launch_options = {
        "headless": True,
        "args": ["--disable-dev-shm-usage", "--no-sandbox"],
    }
    if executable_path:
        launch_options["executable_path"] = executable_path
    return await playwright.chromium.launch(**launch_options)


async def wait_for_resume_ready(page):
    await page.wait_for_function(
        """() =>
          window.__RESUME_RENDER_READY__ === true ||
          document.body?.dataset?.resumeReady === 'true' ||
          document.body?.dataset?.resumeReady === 'error'
        """,
        timeout=30000,
    )
    has_error_state = await page.evaluate("""() => document.body?.dataset?.resumeReady === 'error'""")
    if has_error_state:
        raise RuntimeError("简历预览页加载失败")
    has_empty_state = await page.evaluate("""() => document.body?.innerText?.includes('暂无数据')""")
    if has_empty_state:
        raise RuntimeError("简历预览页未渲染出有效内容")


async def wait_for_client_disconnect(request: Request):
    while True:
        if await request.is_disconnected():
            return
        await asyncio.sleep(0.5)


async def run_until_done_or_disconnected(request: Request, task_coro):
    render_task = asyncio.create_task(task_coro)
    disconnect_task = asyncio.create_task(wait_for_client_disconnect(request))
    done, _ = await asyncio.wait(
        {render_task, disconnect_task},
        return_when=asyncio.FIRST_COMPLETED,
    )

    if disconnect_task in done:
        render_task.cancel()
        await asyncio.gather(render_task, return_exceptions=True)
        raise HTTPException(status_code=499, detail="导出已取消")

    disconnect_task.cancel()
    await asyncio.gather(disconnect_task, return_exceptions=True)
    return await render_task


def validate_export_url(url: str) -> str:
    if not url:
        raise HTTPException(status_code=400, detail="缺少 url 参数")
    parsed = urlparse(url or "")
    host = parsed.hostname
    if parsed.scheme not in {"http", "https"}:
        raise HTTPException(status_code=400, detail="导出 URL 协议不合法")
    if host not in {"127.0.0.1", "localhost", "::1"} or parsed.port != 8888:
        raise HTTPException(status_code=400, detail="导出 URL 只允许本地前端预览页")
    if parsed.path not in {"/resumePreview", "/pdfPreview"}:
        raise HTTPException(status_code=400, detail="导出 URL 路径不合法")
    return url


@router.post("/upload/filesUpload/{path}")
async def upload_files(request: Request, path: str, files: List[UploadFile] = File(...)):
    saved = []
    for file in files:
        relative_path = await save_upload_file(file, path)
        saved.append(build_file_url(request, relative_path))

    return ok(saved)


@router.post("/upload/file/{path}")
async def upload_single_file(request: Request, path: str, file: UploadFile = File(...)):
    relative_path = await save_upload_file(file, path)
    file_url = build_file_url(request, relative_path)
    return ok({"fileUrl": file_url})


async def render_pdf_bytes(url: str) -> bytes:
    from playwright.async_api import async_playwright

    async with EXPORT_SEMAPHORE:
        async with async_playwright() as p:
            browser = await launch_browser(p)
            try:
                page = await browser.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=60000)
                await wait_for_resume_ready(page)
                await page.emulate_media(media="screen")
                return await page.pdf(format="A4", print_background=True)
            finally:
                await browser.close()


async def render_png_bytes(url: str) -> bytes:
    from playwright.async_api import async_playwright

    async with EXPORT_SEMAPHORE:
        async with async_playwright() as p:
            browser = await launch_browser(p)
            try:
                page = await browser.new_page(viewport={"width": 794, "height": 1123})
                await page.goto(url, wait_until="domcontentloaded", timeout=60000)
                await wait_for_resume_ready(page)
                return await page.screenshot(full_page=True)
            finally:
                await browser.close()


@router.post("/pdf/getPdf")
async def get_pdf(request: Request, body: dict):
    url = validate_export_url(body.get("url"))
    try:
        pdf_bytes = await run_until_done_or_disconnected(request, render_pdf_bytes(url))
        return Response(content=pdf_bytes, media_type="application/pdf")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF 生成失败: {e}")


@router.get("/pdf/getPNG")
async def get_png(request: Request, url: str):
    url = validate_export_url(url)
    try:
        png_bytes = await run_until_done_or_disconnected(request, render_png_bytes(url))
        return Response(content=png_bytes, media_type="image/png")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PNG 生成失败: {e}")
