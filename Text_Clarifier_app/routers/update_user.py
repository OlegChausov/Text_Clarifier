from fastapi import Form
from fastapi import Request, APIRouter, Depends, HTTPException
from fastapi.responses import Response, HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from Text_Clarifier_app.models import User
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.template_functions import templates

router = APIRouter()


@router.post("/update_user", response_class=HTMLResponse)
async def update_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user),
    username: str = Form(...),
    email: str = Form(...)
):
    # Проверка уникальности нового username/email
    result = await db.execute(
        select(User).where(
            ((User.username == username) | (User.email == email)) &
            (User.id != current_user.id)
        )
    )
    if result.scalar_one_or_none():
        return templates.TemplateResponse(
            "partials/edit_user_form.html",
            {
                "request": request,
                "user": current_user,
                "message": "Имя или email уже заняты",
                "success": False
            }
        )

    # Обновление данных
    current_user.username = username
    current_user.email = email
    await db.commit()
    await db.refresh(current_user)

    return templates.TemplateResponse(
        "partials/edit_user_form.html",
        {
            "request": request,
            "user": current_user,
            "message": "Данные успешно обновлены",
            "success": True
        }
    )
