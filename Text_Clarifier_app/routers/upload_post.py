from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse

from Text_Clarifier_app.utils.json_utils import make_initial_json, delete_initial_json
from Text_Clarifier_app.utils.template_functions import templates
from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, Form
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import Text, User
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.permission_utils import has_permission
from datetime import datetime
from fastapi.responses import RedirectResponse




router = APIRouter()

@router.get("/upload_post", response_class=HTMLResponse, summary="Форма загрузки текста")
async def upload_post(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    if not await has_permission(current_user.id, "upload_text", db):
        raise HTTPException(status_code=403, detail="Нет прав на загрузку текста")

    return templates.TemplateResponse(
        "upload_form.html",
        {"request": request, "user": current_user}
    )



@router.post("/upload_post", summary="Обработка формы загрузки текста")
async def upload_post_handler(
    filename: str = Form(...),
    autor: str = Form(...),
    content: str = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    if not await has_permission(current_user.id, "upload_text", db):
        raise HTTPException(status_code=403, detail="Нет прав на загрузку текста")

    new_text = Text(
        filename=filename,
        autor=autor,
        content=content,
        created_at=datetime.utcnow(),
        status="draft",
        owner_id=current_user.id
    )

    db.add(new_text)
    await db.commit()
    await db.refresh(new_text)
    await make_initial_json(new_text)

    if not new_text.id:
        await delete_initial_json(new_text.query_json_uuid_name)

    return RedirectResponse(url=f"/user/{current_user.id}", status_code=303)
