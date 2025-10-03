from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.models import RolePermission, User, Permission

async def has_permission(user_id: int, permission_code: str, db: AsyncSession) -> bool:
    stmt = (
        select(RolePermission.enabled)
        .join(User, User.role_id == RolePermission.role_id)
        .join(Permission, Permission.id == RolePermission.permission_id)
        .where(User.id == user_id)
        .where(Permission.code == permission_code)
    )
    result = await db.execute(stmt)
    enabled = result.scalar()
    return bool(enabled)
