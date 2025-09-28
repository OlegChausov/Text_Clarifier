from fastapi import Request

from pydantic import BaseModel
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from Text_Clarifier_app.models import User
from Text_Clarifier_app.database import get_db
from fastapi.responses import HTMLResponse
from Text_Clarifier_app.utils.security import hash_password
from Text_Clarifier_app.utils.template_functions import templates


class UserCreate(BaseModel):
    username: str
    password: str





router = APIRouter()

@router.get("/register", response_class=HTMLResponse, summary="Форма регистрации")
async def show_registration_form(request: Request):
    print("ГЕТ вызван — ДО return")
    response = templates.TemplateResponse("partials/registration_form.html", {"request": request})
    print("ГЕТ вызван — ПОСЛЕ return создан")
    return response





@router.post("/register", response_class=HTMLResponse, summary="Регистрация")
async def register_user(request: Request, db: AsyncSession = Depends(get_db)):
    print("роутер вызван с пост")
    form = await request.form()
    gotten_username = form.get("username")
    gotten_password = form.get("password")

    result = await db.execute(select(User).filter(User.username == gotten_username))
    if result.scalars().first():
        print('рагистрация не прошла')
        return templates.TemplateResponse(
            "partials/registration_message.html",
            {"request": request, "message": f"Имя {gotten_username} занято", "success": False}
        )

    new_user = User(
        username=gotten_username,
        password_hash=hash_password(gotten_password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    print('рагистрация прошла')
    return templates.TemplateResponse("partials/registration_message.html",
        {"request": request, "message": f"Пользователь {gotten_username} зарегистрирован! "
        "Сохраните себе пароль, его нельзя восстановить!", "success": True})


