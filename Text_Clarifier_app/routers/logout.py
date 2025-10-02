from fastapi.responses import RedirectResponse
from fastapi import APIRouter
from fastapi.responses import RedirectResponse
from Text_Clarifier_app.utils.auth_utils import logout_user

router = APIRouter()



@router.get("/logout", response_class=RedirectResponse, summary="Логаут")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    logout_user(response)  # ← удаляет access_token #улаляет куку на бэкенде
    return response # ← новый объект, без URL, без cookie

