

from fastapi.responses import Response
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.database import get_db
from fastapi.responses import HTMLResponse
from fastapi import Request
from sqlalchemy.future import select
from Text_Clarifier_app.utils.security import verify_password
from Text_Clarifier_app.models import User
from Text_Clarifier_app.utils.template_functions import templates
from Text_Clarifier_app.utils.auth_utils import create_jwt_token, set_auth_cookie

router = APIRouter()

async def get_user_by_username(session: AsyncSession, username: str):
    result = await session.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


@router.get("/login", response_class=HTMLResponse, summary="Страница входа")
async def show_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login", response_class=HTMLResponse, summary="Логин")
async def login_user(request: Request, db: AsyncSession = Depends(get_db)):
    form = await request.form()
    username_or_email = form.get("name_or_email")
    password = form.get("password")

    if not username_or_email or not password:
        return templates.TemplateResponse(
            "partials/login_message.html",
            {"request": request, "message": "Введите имя пользователя/email и пароль", "success": False}
        )

    result = await db.execute(
        select(User).where(
            (User.username == username_or_email) | (User.email == username_or_email)
        )
    )
    user = result.scalar_one_or_none()


    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            "partials/login_message.html",
            {"request": request, "message": "Неверное имя пользователя или пароль", "success": False}
        )

    if user.disactivated is True:
        return templates.TemplateResponse(
            "partials/login_message.html",
            {"request": request, "message": "Ваш аккаунт был удален. Для восстановления обратитесь к администратору", "success": False}
        )


    # response = Response(status_code=200)
    # response.headers["HX-Redirect"] = user.get_route() #
    # response.set_cookie(key="user_id", value=str(user.id), httponly=True)
    # return response

    token = create_jwt_token(user.id)
    response = Response(status_code=200)
    response.headers["HX-Redirect"] = user.get_route() #Добавляет HTTP-заголовок HX-RedirectЭто специальный заголовок, который понимает HTMX, а он при получении этого заголовка делает: window.location.href = "/user/..."
    set_auth_cookie(response, token)
    return response



