from jose import jwt
from datetime import datetime, timedelta
from jose import JWTError
from fastapi.responses import Response
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from Text_Clarifier_app.models import User
from fastapi import HTTPException, status
from fastapi import Depends
from Text_Clarifier_app.database import get_db


SECRET_KEY = "your-very-secret-key"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60 * 24  # 1 день

def create_jwt_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(user_id),
        "exp": expire,
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


#Проверка токена в защищённых роутерах #— чтобы извлекать user из токена
async def get_current_user(request: Request, db: AsyncSession) -> User | None:
    token = request.cookies.get("access_token")
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
    except JWTError:
        return None

    user = await db.get(User, user_id)
    if not user or user.disactivated:
        return None
    return user


#задать куку (понадобится во свех роутерах)
def set_auth_cookie(response: Response, token: str):
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,  #httponly=True — защита: JS не сможет прочитать cookie (важно для безопасности)
        secure=True,
        samesite="Strict"
    )



# Защита роутера через Depends
async def require_auth_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    user = await get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return user

# улаляет куку на бэкенде
def logout_user(response: Response):
    response.delete_cookie("access_token")
