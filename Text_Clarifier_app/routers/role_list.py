from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from Text_Clarifier_app.database import get_db
from Text_Clarifier_app.models import Role, Permission, RolePermission, User
from Text_Clarifier_app.utils.auth_utils import require_auth_user
from Text_Clarifier_app.utils.permission_utils import has_permission
from Text_Clarifier_app.utils.template_functions import templates
from fastapi.responses import RedirectResponse
from sqlalchemy import delete


router = APIRouter()

@router.get("/role_list", response_class=HTMLResponse, summary="Список ролей и разрешений")
async def role_list(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    can_change_role = await has_permission(current_user.id, "change_user_role", db)
    if not can_change_role:
        raise HTTPException(status_code=403, detail="Нет прав на просмотр ролей")

    roles = (await db.execute(select(Role))).scalars().all()
    permissions = (await db.execute(select(Permission))).scalars().all()
    role_permissions = (await db.execute(select(RolePermission))).scalars().all()

    permission_matrix = {}
    for rp in role_permissions:
        permission_matrix.setdefault(rp.role_id, {})[rp.permission_id] = rp.enabled

    return templates.TemplateResponse("role_list.html", {
        "request": request,
        "roles": roles,
        "permissions": permissions,
        "permission_matrix": permission_matrix,
        "can_change_role": can_change_role
    })


@router.post("/role_list", summary="Обновление разрешений ролей")
async def update_role_permissions(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    can_change_role = await has_permission(current_user.id, "change_user_role", db)
    if not can_change_role:
        raise HTTPException(status_code=403, detail="Нет прав на изменение ролей")

    form_data = await request.form()
    roles = (await db.execute(select(Role))).scalars().all()
    permissions = (await db.execute(select(Permission))).scalars().all()

    # Очищаем все разрешения
    await db.execute(delete(RolePermission))

    # Перезаписываем по форме
    for role in roles:
        for perm in permissions:
            field_name = f"perm_{role.id}_{perm.id}"
            enabled = field_name in form_data
            db.add(RolePermission(role_id=role.id, permission_id=perm.id, enabled=enabled))

    await db.commit()
    return RedirectResponse(url="/role_list", status_code=303)
