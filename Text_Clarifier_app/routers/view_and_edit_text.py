from typing import Optional
from fastapi import Form
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import Text, User
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.permission_utils import has_permission
from fastapi.templating import Jinja2Templates
from Text_Clarifier_app.utils.template_functions import templates
from fastapi.responses import RedirectResponse
from Text_Clarifier_app.utils.json_utils import make_initial_json, delete_initial_json, patch_initial_json_bulk
from Text_Clarifier_app.utils.json_utils import patch_initial_json_bulk


def parse_optional_float(value: Optional[str]) -> Optional[float]:
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


router = APIRouter()

@router.get("/text/{text_id}", response_class=HTMLResponse)
async def view_and_edit_text(
    request: Request,
    text_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    text = await db.get(Text, text_id)
    if not text:
        raise HTTPException(status_code=404, detail="Текст не найден")

    # 🔐 Проверка прав на просмотр
    if not await has_permission(current_user.id, "view_all_texts", db):
        if not await has_permission(current_user.id, "view_own_texts", db) or text.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Нет прав на просмотр текста")

    # 🔐 Проверка прав на редактирование
    can_edit_text = await has_permission(current_user.id, "edit_text", db)
    can_edit_similarity = await has_permission(current_user.id, "edit_similarity", db)
    can_edit_ai_confidence = await has_permission(current_user.id, "edit_ai_confidence", db)
    can_edit_status = await has_permission(current_user.id, "edit_status", db)

    # 🔐 Проверка прав на удаление
    can_delete = await has_permission(current_user.id, "delete_any_text", db)
    if not can_delete:
        can_delete = await has_permission(current_user.id, "delete_own_texts", db) and text.owner_id == current_user.id

    return templates.TemplateResponse("text_edit.html", {
        "request": request,
        "text": text,
        "can_edit_text": can_edit_text,
        "can_edit_similarity": can_edit_similarity,
        "can_edit_ai_confidence": can_edit_ai_confidence,
        "can_edit_status": can_edit_status,
        "can_delete": can_delete
    })







@router.post("/text/{text_id}")
async def update_text(
    text_id: int,
    autor: str = Form(...),
    content: str = Form(...),
    similarity: Optional[str] = Form(None),
    ai_confidence: Optional[str] = Form(None),
    status: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    text = await db.get(Text, text_id)
    if not text:
        raise HTTPException(status_code=404, detail="Текст не найден")

    if not await has_permission(current_user.id, "edit_text", db) and text.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет прав на редактирование текста")

    updates = {}

    if await has_permission(current_user.id, "edit_text", db):
        text.autor = autor
        text.content = content
        updates["autor"] = autor
        updates["content"] = content

    if await has_permission(current_user.id, "edit_similarity", db):
        text.similarity = parse_optional_float(similarity)
        updates["similarity"] = text.similarity

    if await has_permission(current_user.id, "edit_ai_confidence", db):
        text.ai_confidence = parse_optional_float(ai_confidence)
        updates["ai_confidence"] = text.ai_confidence

    if await has_permission(current_user.id, "edit_status", db):
        text.status = status
        updates["status"] = status

    await db.commit()
    await db.refresh(text)

    if updates:
        await patch_initial_json_bulk(text, updates)

    return RedirectResponse(url=f"/user/{current_user.id}", status_code=303)



