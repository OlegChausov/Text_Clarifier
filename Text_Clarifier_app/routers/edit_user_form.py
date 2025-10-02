from fastapi import Request, APIRouter, Depends, HTTPException
from Text_Clarifier_app.models import User
from fastapi.responses import Response, HTMLResponse
from Text_Clarifier_app.utils.template_functions import templates


from Text_Clarifier_app.utils.auth_utils import require_auth_user

router = APIRouter()

@router.get("/edit_user_form", response_class=HTMLResponse)
async def edit_user_form(
    request: Request,
    current_user: User = Depends(require_auth_user)
):
    return templates.TemplateResponse(
        "partials/edit_user_form.html",
        {"request": request, "user": current_user}
    )

