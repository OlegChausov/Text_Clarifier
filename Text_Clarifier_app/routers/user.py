from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import User
from Text_Clarifier_app.utils.template_functions import templates

router = APIRouter()

async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Не авторизован")

    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return user


@router.get("/user/{id}", response_class=HTMLResponse, summary="Страница пользователя")
async def user_page(id: int, request: Request, current_user: User = Depends(get_current_user)):
    if current_user.id != id:
        raise HTTPException(status_code=403, detail="Доступ запрещён")

    return templates.TemplateResponse("user_page.html", {"request": request, "user": current_user})
