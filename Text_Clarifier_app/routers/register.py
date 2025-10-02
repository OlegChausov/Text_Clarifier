from fastapi import Request, APIRouter, Depends, HTTPException
from fastapi.responses import Response, HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from Text_Clarifier_app.models import User
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.utils.auth_utils import create_jwt_token, set_auth_cookie
from Text_Clarifier_app.utils.security import hash_password
from Text_Clarifier_app.utils.template_functions import templates
import re

# Кастомная проверка это вообще имэйл ввели или что-то другое
# EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"




router = APIRouter()

@router.get("/register", response_class=HTMLResponse, summary="Страница регистрации")
async def show_registration_page(request: Request):
    return templates.TemplateResponse("registration.html", {"request": request})


@router.post("/register", response_class=HTMLResponse, summary="Регистрация")
async def register_user(request: Request, db: AsyncSession = Depends(get_db)):
    form = await request.form()
    username = form.get("username")
    email = form.get("email")
    password = form.get("password")
    confirm_password = form.get("confirm_password")

    # # Кастомная проверка это вообще имэйл ввели или что-то другое. Вообще не нужна т.к. браузер сам проверяет
    # if not re.match(EMAIL_REGEX, email):
    #     return templates.TemplateResponse(
    #         "partials/registration_message.html",
    #         {
    #             "request": request,
    #             "message": "Некорректный email",
    #             "success": False
    #         }
    #     )

    # Проверка совпадения паролей
    if password != confirm_password:
        return templates.TemplateResponse(
            "partials/registration_message.html",
            {
                "request": request,
                "message": "Несовпадение паролей, введите заново",
                "success": False
            }
        )

    # Проверка уникальности username и email
    existing_user = await db.execute(
        select(User).where((User.username == username) | (User.email == email))
    )
    if existing_user.scalar_one_or_none():
        return templates.TemplateResponse(
            "partials/registration_message.html",
            {
                "request": request,
                "message": f"Имя или email уже заняты",
                "success": False
            }
        )

    # ДЛЯ ПРОДАКШНА СДЕЛАТЬ ПРОВЕРКУ СЛОЖНОСТИ ПАРОЛЯ!

    # Создание нового пользователя
    new_user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        disactivated=False,
        role="simple_user"
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # Установка cookie и редирект сразу на страничку
    response = Response(status_code=200)
    token = create_jwt_token(new_user.id)
    set_auth_cookie(response, token)
    response.headers["HX-Redirect"] = new_user.get_route()
    return response
