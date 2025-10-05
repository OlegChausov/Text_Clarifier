from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import User, Role
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.permission_utils import has_permission
from Text_Clarifier_app.utils.template_functions import templates
from fastapi.responses import RedirectResponse


router = APIRouter()

@router.get("/user_list", response_class=HTMLResponse, summary="Список пользователей")
async def user_list(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    # 🔐 Проверка прав
    can_change_role = await has_permission(current_user.id, "change_user_role", db)
    can_delete_user = await has_permission(current_user.id, "delete_user", db)

    if not can_change_role and not can_delete_user:
        raise HTTPException(status_code=403, detail="Нет прав на просмотр списка пользователей")

    # 📦 Получаем всех пользователей и роли
    users = (await db.execute(select(User))).scalars().all()
    roles = (await db.execute(select(Role))).scalars().all()

    return templates.TemplateResponse("user_list.html", {
        "request": request,
        "users": users,
        "roles": roles,
        "can_change_role": can_change_role,
        "can_delete_user": can_delete_user
    })



@router.post("/user_list", summary="Массовое обновление ролей и удаление пользователей")
async def update_roles_and_delete_users(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    form_data = await request.form()

    # 🔐 Проверка прав
    can_change_role = await has_permission(current_user.id, "change_user_role", db)
    can_delete_user = await has_permission(current_user.id, "delete_user", db)

    if not can_change_role and not can_delete_user:
        raise HTTPException(status_code=403, detail="Нет прав на изменение или удаление пользователей")

    # 📦 Получаем всех пользователей
    users = (await db.execute(select(User))).scalars().all()

    updated_roles = 0
    deleted_users = 0

    for user in users:
        # 🔄 Обновление роли
        if can_change_role:
            role_field = f"role_{user.id}"
            if role_field in form_data:
                new_role_id = int(form_data[role_field])
                if user.role_id != new_role_id:
                    user.role_id = new_role_id
                    updated_roles += 1

        # 🗑️ Удаление пользователя
        if can_delete_user:
            delete_field = f"delete_{user.id}"
            if delete_field in form_data:
                # Защита от самоуничтожения
                if user.id == current_user.id:
                    continue  # нельзя удалить себя
                await db.delete(user)
                deleted_users += 1

    await db.commit()

    #  Можно добавить логирование или flash-сообщение
    return RedirectResponse(url="/user_list", status_code=303)
