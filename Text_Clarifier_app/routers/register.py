from fastapi import Request
from fastapi.responses import Response
from pydantic import BaseModel
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from Text_Clarifier_app.models import User
from Text_Clarifier_app.database import get_db
from fastapi.responses import HTMLResponse
from Text_Clarifier_app.utils.security import hash_password
from Text_Clarifier_app.utils.template_functions import templates


# class UserCreate(BaseModel):
#     username: str
#     password: str





router = APIRouter()

@router.get("/register", response_class=HTMLResponse, summary="Страница регистрации")
async def show_registration_page(request: Request):
    return templates.TemplateResponse("registration.html", {"request": request})


@router.post("/register", response_class=HTMLResponse, summary="Регистрация")
async def register_user(request: Request, db: AsyncSession = Depends(get_db)):
    form = await request.form()
    username = form.get("username")
    password = form.get("password")

    result = await db.execute(select(User).where(User.username == username))
    if result.scalar_one_or_none():
        return templates.TemplateResponse(
            "partials/registration_message.html",
            {"request": request, "message": f"Имя {username} занято", "success": False}
        )

    new_user = User(username=username, password_hash=hash_password(password))
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    response = Response(status_code=200)
    response.set_cookie(key="user_id", value=str(new_user.id), httponly=True)
    response.headers["HX-Redirect"] = f"/user/{new_user.id}"
    return response



