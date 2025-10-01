from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.models import User, Text
from sqlalchemy import update
from Text_Clarifier_app.database import get_db
from fastapi.responses import RedirectResponse


router = APIRouter()


@router.post("/delete-account", response_class=HTMLResponse)
async def delete_account(request: Request, db: AsyncSession = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    if not user_id:
        return HTMLResponse("Ошибка: не авторизован", status_code=401)

    await db.execute(
        update(User)
        .where(User.id == int(user_id))
        .values(disactivated=True)
    )
    await db.commit()

    response = HTMLResponse("<p>Аккаунт помечен как удалён</p>")
    response.delete_cookie("user_id")
    response.headers["HX-Redirect"] = "login"

    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("user_id")

    return response

