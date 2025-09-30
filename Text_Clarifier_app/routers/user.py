from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import User, Text
from Text_Clarifier_app.utils.template_functions import templates

router = APIRouter()

@router.get("/user/{id}", response_class=HTMLResponse, summary="Страница пользователя")
async def user_page(
    id: int,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Не авторизован")

    result = await db.execute(select(User).where(User.id == int(user_id)))
    current_user = result.scalar_one_or_none()
    if not current_user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    if current_user.id != id:
        raise HTTPException(status_code=403, detail="Доступ запрещён")

    stmt = select(Text).where(Text.owner_id == current_user.id)
    text_result = await db.execute(stmt)
    text_objects = text_result.scalars().all()

    return templates.TemplateResponse(
        "user_page.html",
        {"request": request, "user": current_user, "text_objects": text_objects}
    )
