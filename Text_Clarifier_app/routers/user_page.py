from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import User, Text
from Text_Clarifier_app.utils.template_functions import templates
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.permission_utils import has_permission


router = APIRouter()

@router.get("/user/{id}", response_class=HTMLResponse, summary="Страница пользователя")
async def user_page(
    id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):

    if current_user.id != id:
        raise HTTPException(status_code=403, detail="Доступ запрещён")


    if await has_permission(current_user.id, "view_all_texts", db):
        stmt = select(Text)
    elif await has_permission(current_user.id, "view_own_texts", db):
        stmt = select(Text).where(Text.owner_id == current_user.id)
    else:
        stmt = None

    if stmt is not None:
        result = await db.execute(stmt)
        text_objects = result.scalars().all()
    else:
        text_objects = None

    can_delete_user = await has_permission(current_user.id, "delete_user", db)
    can_change_role = await has_permission(current_user.id, "change_user_role", db)



    return templates.TemplateResponse(
        "user_page.html",
        {
            "request": request,
            "user": current_user,
            "text_objects": text_objects,
            "can_delete_user": can_delete_user,
            "can_change_role": can_change_role
        }
    )
