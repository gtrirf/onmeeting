"""Request dependencies: the database session, the signed-in user and
workspace access checks (ADR-0010: Owner and Member)."""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Path
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from onmeeting.core.db import get_session
from onmeeting.core.errors import Forbidden, NotFound, Unauthorized
from onmeeting.core.security import decode_access_token
from onmeeting.models import Member, User, Workspace

SessionDep = Annotated[AsyncSession, Depends(get_session)]

_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    if credentials is None:
        raise Unauthorized("Tizimga kiring")
    user = await session.get(User, decode_access_token(credentials.credentials))
    if user is None:
        raise Unauthorized("Foydalanuvchi topilmadi")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@dataclass(frozen=True)
class WorkspaceAccess:
    workspace: Workspace
    user: User

    @property
    def is_owner(self) -> bool:
        return self.workspace.owner_id == self.user.id

    def require_owner(self) -> None:
        if not self.is_owner:
            raise Forbidden("Bu amalni faqat workspace Owner'i bajara oladi")


async def get_workspace_access(
    session: SessionDep,
    user: CurrentUser,
    workspace_id: Annotated[int, Path()],
) -> WorkspaceAccess:
    """Every workspace route goes through this check. A non-member gets 404,
    so the workspace's existence is not revealed."""
    row = (
        await session.execute(
            select(Workspace)
            .join(Member, Member.workspace_id == Workspace.id)
            .where(Workspace.id == workspace_id, Member.member_id == user.id)
        )
    ).scalar_one_or_none()
    if row is None:
        raise NotFound("Workspace topilmadi")
    return WorkspaceAccess(workspace=row, user=user)


WorkspaceDep = Annotated[WorkspaceAccess, Depends(get_workspace_access)]
