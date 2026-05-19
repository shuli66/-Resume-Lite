from copy import deepcopy
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, List
import uuid, json, pathlib

from database import get_db, UserResume
from routers.common import (
    find_system_template,
    get_template_cover,
    get_template_id,
    get_template_title,
    load_template_source,
    serialize_system_template,
)

router = APIRouter(prefix="/huajian")


def ok(data=None, message="success"):
    return {"status": 200, "message": message, "data": data}


def err(message="error", code=400):
    return JSONResponse(status_code=200, content={"status": code, "message": message, "data": None})


TEMPLATES_JSON = pathlib.Path(__file__).parent.parent.parent / "public" / "static" / "templates.json"


def load_templates() -> List[Dict]:
    if TEMPLATES_JSON.exists():
        return json.loads(TEMPLATES_JSON.read_text(encoding="utf-8"))
    return []


def _template_sort_date(tpl: Dict):
    value = tpl.get("updateDate") or tpl.get("createDate") or {}
    if isinstance(value, dict):
        return value.get("$date", "")
    return str(value or "")


def _matches_category(tpl: Dict, category: str = "") -> bool:
    if not category:
        return True
    style_map = {
        "classic": "经典",
        "simple": "简洁",
        "creative": "创意",
        "fashion": "时尚",
    }
    expected = style_map.get(category, category)
    return tpl.get("template_style") == expected


@router.get("/common/getTemplateList")
def get_template_list(
    page: int = 1,
    limit: int = 20,
    category: str = "",
    sort: str = "",
    db: Session = Depends(get_db),
):
    templates = load_template_source()
    templates = [tpl for tpl in templates if _matches_category(tpl, category)]
    if sort == "time":
        templates = sorted(templates, key=_template_sort_date, reverse=True)

    formatted_templates = []
    for tpl in templates:
        item = serialize_system_template(tpl)
        template_id = item.get("ID", "")
        title = item.get("template_title", "")
        cover = item.get("template_cover", "")
        formatted_templates.append({
            "_id": template_id,
            "ID": template_id,
            "NAME": title,
            "template_title": title,
            "template_cover": cover,
            "template_views": item.get("template_views", 0),
            "template_status": item.get("template_status", 1),
            "ONLINE_LINK": item.get("page", ""),
            "previewUrl": cover,
            "LIKES": 0,
            "VIEWS": item.get("template_views", 0),
            "commentCount": 0,
            "seo": item.get("seo", {}),
            "page": item.get("page", ""),
            "userInfo": {
                "name": "系统模板",
                "userId": "system",
                "avatar": ""
            }
        })

    start = (page - 1) * limit
    return ok({
        "list": formatted_templates[start: start + limit],
        "page": {
            "count": len(formatted_templates),
            "currentPage": page,
            "pageSize": limit
        }
    })


DEFAULT_TEMPLATE_JSON = {
    "ID": "",
    "NAME": "",
    "TITLE": "我的简历",
    "LAYOUT": "classical",
    "COMPONENTS": [],
    "GLOBAL_STYLE": {
        "themeColor": "#079cfa",
        "firstTitleFontSize": "20px",
        "secondTitleFontSize": "14px",
        "textFontSize": "14px",
        "secondTitleColor": "#666",
        "textFontColor": "#757575",
        "secondTitleWeight": 600,
        "textFontWeight": 500,
        "pTopBottom": "0",
        "pLeftRight": "",
        "modelMarginTop": "0px",
        "modelMarginBottom": "45px",
        "leftWidth": "",
        "rightWidth": "",
        "leftThemeColor": "",
        "rightThemeColor": "",
        "resumeBackgroundCom": ""
    }
}


@router.get("/resume/template/{template_id}")
def get_template_info(template_id: str, db: Session = Depends(get_db)):
    tpl = find_system_template(template_id)
    if tpl:
        title = get_template_title(tpl)
        template_json = deepcopy(tpl.get("template_json") or {})
        template_data = deepcopy(DEFAULT_TEMPLATE_JSON)
        template_data.update({
            "ID": get_template_id(tpl),
            "NAME": title,
            "TITLE": title,
            "template_title": title,
            "template_cover": get_template_cover(tpl),
            "template_json": template_json,
        })
        if isinstance(template_json, dict):
            template_data["COMPONENTS"] = deepcopy(template_json.get("componentsTree") or [])
            template_data["GLOBAL_STYLE"].update(deepcopy(template_json.get("css") or {}))
        return ok(template_data)

    resume = db.query(UserResume).filter(UserResume.id == template_id).first()
    if resume:
        return ok(json.loads(resume.resume_json))

    return err("模板不存在", 404)


@router.get("/resume/templateReset/{template_id}")
def get_template_reset(template_id: str, db: Session = Depends(get_db)):
    return get_template_info(template_id, db)


@router.post("/userresume/template")
def save_user_resume(body: dict, db: Session = Depends(get_db)):
    resume_id = body.get("ID") or str(uuid.uuid4())
    title = body.get("TITLE", "我的简历")
    templates = load_templates()
    template_ids = {tpl.get("id") for tpl in templates}

    if resume_id in template_ids:
        body["SOURCE_TEMPLATE_ID"] = resume_id
        resume_id = str(uuid.uuid4())

    existing = db.query(UserResume).filter(UserResume.id == resume_id).first()
    if existing:
        existing.resume_json = json.dumps(body, ensure_ascii=False)
        existing.title = title
        existing.updated_at = datetime.utcnow()
    else:
        body["ID"] = resume_id
        db.add(UserResume(
            id=resume_id,
            title=title,
            resume_json=json.dumps(body, ensure_ascii=False),
        ))
    db.commit()
    return ok({"ID": resume_id}, "保存成功")


@router.get("/userresume/templateList")
def get_user_resume_list(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    query = db.query(UserResume)
    total = query.count()
    resumes = query.order_by(UserResume.updated_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return ok({
        "list": [_resume_to_dict(r) for r in resumes],
        "total": total,
        "page": {
            "count": total,
            "currentPage": page,
            "pageSize": limit,
        },
    })


@router.delete("/userresume/deleteResume/{resume_id}")
def delete_user_resume(resume_id: str, db: Session = Depends(get_db)):
    resume = db.query(UserResume).filter(UserResume.id == resume_id).first()
    if not resume:
        return err("简历不存在", 404)
    db.delete(resume)
    db.commit()
    return ok(message="删除成功")


def _resume_to_dict(r: UserResume) -> dict:
    data = json.loads(r.resume_json)
    data["ID"] = r.id
    data["TITLE"] = data.get("template_title") or r.title
    data["updatedAt"] = r.updated_at.isoformat() if r.updated_at else ""
    data["template_name"] = data.get("template_title") or r.title
    data["created_at"] = r.created_at.isoformat() if r.created_at else ""

    template_id = (
        data.get("SOURCE_TEMPLATE_ID")
        or data.get("source_template_id")
        or data.get("ID")
    )
    template_meta = next((tpl for tpl in load_templates() if tpl.get("id") == template_id), None)
    if template_meta:
        data["previewUrl"] = template_meta.get("seo", {}).get("imageUrl", "")

    if not data.get("previewUrl") and data.get("template_cover"):
        data["previewUrl"] = data.get("template_cover")

    if not data.get("previewUrl"):
        data["previewUrl"] = "https://via.placeholder.com/300x400?text=Resume"
    return data
