from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.models import User, Text
from sqlalchemy import update
from Text_Clarifier_app.database import get_db
from fastapi.responses import RedirectResponse

from Text_Clarifier_app.utils.auth_utils import logout_user, require_auth_user

router = APIRouter()


@router.post("/delete-account", response_class=HTMLResponse, summary="Удаление аккаунта")
async def delete_account(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    await db.execute(
        update(User)
        .where(User.id == current_user.id)
        .values(disactivated=True)
    )
    await db.commit()

    response = HTMLResponse("<p>Аккаунт помечен как удалён</p>")
    logout_user(response)  # удаляет access_token
    response.headers["HX-Redirect"] = "/login"
    return response

