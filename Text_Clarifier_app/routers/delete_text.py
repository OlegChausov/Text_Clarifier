from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from Text_Clarifier_app.config import INITIAL_JSON_DIR
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import Text, User
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.json_utils import delete_initial_json
from Text_Clarifier_app.utils.permission_utils import has_permission
from fastapi.responses import RedirectResponse




router = APIRouter()

@router.post("/text/{text_id}/delete", summary="Удаление текста")
async def delete_text(
    text_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    text = await db.get(Text, text_id)
    if not text:
        raise HTTPException(status_code=404, detail="Текст не найден")

    # Проверка прав на удаление
    can_delete = await has_permission(current_user.id, "delete_any_text", db)
    if not can_delete:
        can_delete = await has_permission(current_user.id, "delete_own_texts", db) and text.owner_id == current_user.id

    if not can_delete:
        raise HTTPException(status_code=403, detail="Нет прав на удаление текста")

    await delete_initial_json(text.query_json_uuid_name, INITIAL_JSON_DIR)
    await db.delete(text)
    await db.commit()



    return RedirectResponse(url=f"/user/{current_user.id}", status_code=303)
