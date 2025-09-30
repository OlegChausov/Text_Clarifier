from fastapi.responses import RedirectResponse
from fastapi import APIRouter
from fastapi.responses import RedirectResponse


router = APIRouter()


@router.get("/logout", response_class=RedirectResponse, summary="Логаут")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("user_id")
    return response  # ← новый объект, без URL, без cookie

