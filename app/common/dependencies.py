import jwt
from fastapi import Depends, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from config import settings
from database import get_db
from app.common.exceptions import CredentialsException
from app.auth.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            print("[DEBUG] user_id is None")
            raise CredentialsException()
    except jwt.PyJWTError as e:
        print(f"[DEBUG] PyJWTError: {e}")
        raise CredentialsException()

    import uuid
    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        print(f"[DEBUG] Invalid UUID: {user_id}")
        raise CredentialsException()

    result = await db.execute(select(User).where(User.id == user_uuid))
    user = result.scalars().first()
    
    if user is None:
        raise CredentialsException()
    if not user.is_active:
        from fastapi import HTTPException
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return user
