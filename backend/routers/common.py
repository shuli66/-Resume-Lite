from copy import deepcopy
from functools import lru_cache
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db, WebsiteConfig, UserResume
from datetime import datetime
import json
import pathlib
import uuid

router = APIRouter(prefix="/huajian")

ROOT_DIR = pathlib.Path(__file__).parent.parent.parent
SSR_TEMPLATES_JSON = ROOT_DIR / "ssr-data" / "resume.templates.json"
PUBLIC_TEMPLATES_JSON = ROOT_DIR / "public" / "static" / "templates.json"


def ok(data=None, message="success"):
    return {"status": 200, "message": message, "data": data}


@lru_cache(maxsize=1)
def load_template_source():
    if SSR_TEMPLATES_JSON.exists():
        return json.loads(SSR_TEMPLATES_JSON.read_text(encoding="utf-8"))
    return []


@lru_cache(maxsize=1)
def load_template_meta_map():
    if not PUBLIC_TEMPLATES_JSON.exists():
        return {}
    meta_list = json.loads(PUBLIC_TEMPLATES_JSON.read_text(encoding="utf-8"))
    return {item.get("id"): item for item in meta_list}


def get_template_id(item: dict) -> str:
    raw_id = item.get("_id") or item.get("ID") or item.get("id") or ""
    if isinstance(raw_id, dict):
        return raw_id.get("$oid", "")
    return str(raw_id or "")


def get_template_cover(item: dict) -> str:
    return item.get("template_cover") or item.get("templateCover") or ""


def get_template_title(item: dict) -> str:
    return item.get("template_title") or item.get("templateTitle") or "我的简历"


def serialize_system_template(item: dict) -> dict:
    template_id = get_template_id(item)
    meta = load_template_meta_map().get(template_id, {})
    return {
        "_id": template_id,
        "ID": template_id,
        "template_title": get_template_title(item),
        "template_style": item.get("template_style", ""),
        "template_use": item.get("template_use", ""),
        "template_industry": item.get("template_industry", ""),
        "template_post": item.get("template_post", ""),
        "template_cover": get_template_cover(item),
        "template_views": item.get("template_views", 0),
        "template_status": item.get("template_status", 1),
        "template_json": deepcopy(item.get("template_json") or {}),
        "seo": meta.get("seo", {}),
        "page": meta.get("page", ""),
    }


def find_system_template(template_id: str):
    for item in load_template_source():
        if get_template_id(item) == template_id:
            return item
    return None


def normalize_template_json_title(template_json: dict, title: str):
    if not isinstance(template_json, dict):
        return template_json
    template_json.setdefault("config", {})
    template_json["config"]["title"] = title
    template_json.setdefault("props", {})
    template_json["props"]["title"] = title
    return template_json


def build_user_template_record(resume: UserResume):
    raw = json.loads(resume.resume_json)

    if raw.get("template_json"):
        template_json = deepcopy(raw.get("template_json") or {})
        title = (
            raw.get("template_title")
            or template_json.get("config", {}).get("title")
            or resume.title
            or "我的简历"
        )
        source_template_id = raw.get("source_template_id") or raw.get("SOURCE_TEMPLATE_ID")
    else:
        source_template_id = raw.get("SOURCE_TEMPLATE_ID") or raw.get("source_template_id")
        source_template = find_system_template(source_template_id) if source_template_id else None
        if not source_template:
            return None
        template_json = deepcopy(source_template.get("template_json") or {})
        title = raw.get("TITLE") or raw.get("NAME") or resume.title or get_template_title(source_template)

    normalize_template_json_title(template_json, title)
    source_template = find_system_template(source_template_id) if source_template_id else None

    return {
        "_id": resume.id,
        "ID": resume.id,
        "template_id": resume.id,
        "template_title": title,
        "template_cover": get_template_cover(source_template) if source_template else "",
        "template_json": template_json,
        "source_template_id": source_template_id or "",
        "updateDate": resume.updated_at.isoformat() if resume.updated_at else "",
        "createDate": resume.created_at.isoformat() if resume.created_at else "",
    }


@router.get("/common/addWebsiteViews")
def add_website_views():
    return ok()


@router.get("/common/getIndexMenuList")
def get_index_menu_list():
    return ok([])


@router.get("/common/getTodayAttendancePersonTotal")
def get_today_attendance():
    return ok(0)


@router.get("/common/getMembershipConfigsByUser")
def get_membership_configs():
    return ok([])


@router.get("/common/templateList")
def get_template_list_common(page: int = 1, limit: int = 8, templateStatus: int = 1):
    templates = [serialize_system_template(item) for item in load_template_source()]
    start = max(page - 1, 0) * limit
    page_list = templates[start : start + limit]
    return ok(
        {
            "list": page_list,
            "page": {
                "count": len(templates),
                "currentPage": page,
                "pageSize": limit,
            },
            "total": len(templates),
        }
    )


@router.get("/common/template/{template_id}")
def get_template_by_id(template_id: str, db: Session = Depends(get_db)):
    system_template = find_system_template(template_id)
    if system_template:
        return ok(serialize_system_template(system_template))

    resume = db.query(UserResume).filter(UserResume.id == template_id).first()
    if not resume:
        return {"status": 404, "message": "模板不存在", "data": None}

    user_template = build_user_template_record(resume)
    if not user_template:
        return {"status": 404, "message": "模板不存在", "data": None}
    return ok(user_template)


@router.post("/createUserTemplate/saveDraft")
def save_draft(body: dict, db: Session = Depends(get_db)):
    template_id = body.get("templateId") or ""
    template_json = deepcopy(body.get("templateJson") or {})
    save_type = body.get("saveType", "auto")

    title = (
        template_json.get("config", {}).get("title")
        or template_json.get("props", {}).get("title")
        or "我的简历"
    )

    system_template = find_system_template(template_id)
    if system_template:
        resume_id = uuid.uuid4().hex
        source_template_id = template_id
    else:
        resume_id = template_id or uuid.uuid4().hex
        existing_resume = db.query(UserResume).filter(UserResume.id == resume_id).first()
        existing_raw = json.loads(existing_resume.resume_json) if existing_resume else {}
        source_template_id = (
            existing_raw.get("source_template_id")
            or existing_raw.get("SOURCE_TEMPLATE_ID")
            or ""
        )

    normalize_template_json_title(template_json, title)

    payload = {
        "template_id": resume_id,
        "template_title": title,
        "template_json": template_json,
        "source_template_id": source_template_id,
        "save_type": save_type,
    }

    existing = db.query(UserResume).filter(UserResume.id == resume_id).first()
    if existing:
        existing.title = title
        existing.resume_json = json.dumps(payload, ensure_ascii=False)
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        saved_resume = existing
    else:
        saved_resume = UserResume(
            id=resume_id,
            title=title,
            resume_json=json.dumps(payload, ensure_ascii=False),
            is_draft=True,
        )
        db.add(saved_resume)
        db.commit()
        db.refresh(saved_resume)

    return ok(
        {
            "status": 200,
            "message": "保存成功",
            "data": {
                "id": saved_resume.id,
                "templateId": saved_resume.id,
                "updateDate": saved_resume.updated_at.isoformat() if saved_resume.updated_at else "",
            },
        }
    )


@router.get("/createUserTemplate/getMyResumeList")
def get_my_resume_list(page: int = 1, limit: int = 6, db: Session = Depends(get_db)):
    query = db.query(UserResume).order_by(UserResume.updated_at.desc())
    total = query.count()
    resumes = query.offset(max(page - 1, 0) * limit).limit(limit).all()
    items = [item for item in (build_user_template_record(resume) for resume in resumes) if item]
    return ok(
        {
            "status": 200,
            "message": "success",
            "data": {
                "list": items,
                "page": {
                    "count": total,
                    "currentPage": page,
                    "pageSize": limit,
                },
            },
        }
    )


@router.post("/createUserTemplate/getVersionHistory")
def get_version_history(body: dict):
    return ok({"status": 200, "message": "success", "data": []})


@router.post("/createUserTemplate/clearVersionHistory")
def clear_version_history(body: dict):
    return ok({"status": 200, "message": "清空成功", "data": None})


@router.post("/createUserTemplate/rollbackVersion")
def rollback_version(body: dict, db: Session = Depends(get_db)):
    template_id = body.get("templateId")
    if not template_id:
        return {"status": 200, "message": "success", "data": {"status": 400, "message": "缺少 templateId", "data": None}}

    resume = db.query(UserResume).filter(UserResume.id == template_id).first()
    if not resume:
        return {"status": 200, "message": "success", "data": {"status": 404, "message": "简历不存在", "data": None}}

    current = build_user_template_record(resume)
    if not current:
        return {"status": 200, "message": "success", "data": {"status": 404, "message": "简历不存在", "data": None}}

    return {
        "status": 200,
        "message": "success",
        "template_title": current["template_title"],
        "data": {
            "status": 200,
            "message": "success",
            "data": current,
        },
    }


@router.get("/common/getWebAnalycData")
def get_web_analytic_data():
    return ok({
        "todayVisitCount": 0,
        "totalVisitCount": 0,
        "totalUserCount": 0,
        "totalResumeCount": 0,
    })


@router.get("/common/getVXQunListUnauth")
def get_vxqun_list():
    return ok([])


@router.get("/common/getLinksList")
def get_links_list(page: int = 1, limit: int = 20):
    return ok({"list": [], "total": 0})


@router.get("/online-users/count")
def get_online_users_count():
    return ok(0)


@router.post("/online-users/heartbeat/{session_id}")
def online_users_heartbeat(session_id: str):
    return ok()


@router.get("/common/getIntegralPayNumber")
def get_integral_pay_number(goodsId: str = ""):
    return ok(0)


@router.get("/pdf/addMakeResumeCount")
def add_make_resume_count():
    return ok()


@router.get("/common/getWebsiteConfig")
def get_website_config(db: Session = Depends(get_db)):
    cfg = db.query(WebsiteConfig).first()
    if not cfg:
        cfg = WebsiteConfig()
        db.add(cfg)
        db.commit()
    return {
        "status": 200,
        "message": "success",
        "data": {
            "website_title": cfg.website_title,
            "open_sign": False,
            "all_free": True,
            "open_comment": False,
            "open_person_in": False,
            "open_get_source_code": False,
            "open_sign_in": False,
            "open_business": False,
            "open_sponsor": False,
            "open_membership": False,
            "open_homne_menu": False,
            "open_invite_register": False,
            "open_friend_circle_share": False,
            "open_xiaohongshu_share": False,
            "open_jobzx": False,
        },
    }


@router.get("/common/getCategoryList")
def get_category_list():
    categories = [
        {"category_label": "经典", "category_value": "classic"},
        {"category_label": "简洁", "category_value": "simple"},
        {"category_label": "创意", "category_value": "creative"},
        {"category_label": "时尚", "category_value": "fashion"},
    ]
    return {"status": 200, "data": categories}


@router.get("/common/getCommentList")
def get_comment_list(commentTypeId: str = "", commentType: str = "", page: int = 1, limit: int = 10):
    return ok({
        "list": [],
        "page": {
            "count": 0,
            "currentPage": page,
            "pageSize": limit
        }
    })


@router.post("/common/addComment")
def add_comment(body: dict):
    return ok(message="评论功能已禁用")


@router.delete("/common/deleteComment/{comment_id}")
def delete_comment(comment_id: str):
    return ok(message="评论功能已禁用")


@router.get("/userLikeComment/getUserLikeCommentIds")
def get_user_like_comment_ids(commentType: str = "", commentTypeId: str = ""):
    return ok([])
