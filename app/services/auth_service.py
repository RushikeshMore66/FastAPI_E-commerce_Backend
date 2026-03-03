from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.core.security import verify_password, get_password_hash
from app.repositories.user import user_repo
from app.models.user import User
from app.schemas.user import UserCreate

class AuthService:
    async def authenticate(self, db: AsyncSession, email: str, password: str) -> Optional[User]:
        user = await user_repo.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    async def create_user(self, db: AsyncSession, user_in: UserCreate) -> User:
        user = await user_repo.get_by_email(db, email=user_in.email)
        if user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists."
            )

        hashed_password = get_password_hash(user_in.password)
        create_data = user_in.model_dump()
        create_data.pop("password")
        create_data["hashed_password"] = hashed_password

        # Not using the generic create since we manipulated the dict, we do it manually or via a DB dict
        db_obj = User(**create_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

auth_service = AuthService()
