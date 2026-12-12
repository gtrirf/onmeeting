"""Registration, sign-in and the current user."""

from fastapi import APIRouter, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select

from onmeeting.api.deps import CurrentUser, SessionDep
from onmeeting.core.errors import Conflict, Unauthorized
from onmeeting.core.security import create_access_token, hash_password, verify_password
from onmeeting.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterIn(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    name: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


def _token_for(user: User) -> TokenOut:
    return TokenOut(
        access_token=create_access_token(user.id),
        user=UserOut(id=user.id, email=user.email, name=user.name),
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(body: RegisterIn, session: SessionDep) -> TokenOut:
    email = body.email.lower()
    exists = await session.scalar(select(func.count()).where(User.email == email))
    if exists:
        raise Conflict("Bu email bilan foydalanuvchi bor")
    user = User(email=email, name=body.name.strip(), password=hash_password(body.password))
    session.add(user)
    await session.commit()
    return _token_for(user)


@router.post("/login")
async def login(body: LoginIn, session: SessionDep) -> TokenOut:
    user = await session.scalar(select(User).where(User.email == body.email.lower()))
    if user is None or not verify_password(body.password, user.password):
        raise Unauthorized("Email yoki parol noto'g'ri")
    return _token_for(user)


@router.get("/me")
async def me(user: CurrentUser) -> UserOut:
    return UserOut(id=user.id, email=user.email, name=user.name)
