"""Workspaces and their members. Users create workspaces themselves; the creator
is the Owner, and only the Owner adds or removes members (ADR-0010)."""

from datetime import datetime

from fastapi import APIRouter, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import delete, func, select

from onmeeting.api.deps import CurrentUser, SessionDep, WorkspaceDep
from onmeeting.core.errors import Conflict, NotFound
from onmeeting.models import Member, User, Workspace

router = APIRouter(prefix="/api/workspaces", tags=["workspaces"])


class WorkspaceIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class WorkspaceOut(BaseModel):
    id: int
    name: str
    role: str
    member_count: int
    created_at: datetime


class MemberIn(BaseModel):
    email: EmailStr


class MemberOut(BaseModel):
    user_id: int
    name: str
    email: str
    role: str
    joined_at: datetime


def _role(workspace: Workspace, user_id: int) -> str:
    return "owner" if workspace.owner_id == user_id else "member"


@router.get("")
async def list_workspaces(user: CurrentUser, session: SessionDep) -> list[WorkspaceOut]:
    counts = (
        select(Member.workspace_id, func.count().label("n"))
        .group_by(Member.workspace_id)
        .subquery()
    )
    rows = await session.execute(
        select(Workspace, counts.c.n)
        .join(Member, Member.workspace_id == Workspace.id)
        .join(counts, counts.c.workspace_id == Workspace.id)
        .where(Member.member_id == user.id)
        .order_by(Workspace.created_at)
    )
    return [
        WorkspaceOut(
            id=ws.id,
            name=ws.name,
            role=_role(ws, user.id),
            member_count=n,
            created_at=ws.created_at,
        )
        for ws, n in rows
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_workspace(
    body: WorkspaceIn, user: CurrentUser, session: SessionDep
) -> WorkspaceOut:
    workspace = Workspace(name=body.name.strip(), owner_id=user.id)
    session.add(workspace)
    await session.flush()
    session.add(Member(member_id=user.id, workspace_id=workspace.id))
    await session.commit()
    return WorkspaceOut(
        id=workspace.id,
        name=workspace.name,
        role="owner",
        member_count=1,
        created_at=workspace.created_at,
    )


@router.patch("/{workspace_id}")
async def rename_workspace(
    body: WorkspaceIn, access: WorkspaceDep, session: SessionDep
) -> WorkspaceOut:
    access.require_owner()
    access.workspace.name = body.name.strip()
    await session.commit()
    count = await session.scalar(
        select(func.count()).where(Member.workspace_id == access.workspace.id)
    )
    return WorkspaceOut(
        id=access.workspace.id,
        name=access.workspace.name,
        role="owner",
        member_count=count or 0,
        created_at=access.workspace.created_at,
    )


@router.get("/{workspace_id}/members")
async def list_members(access: WorkspaceDep, session: SessionDep) -> list[MemberOut]:
    rows = await session.execute(
        select(User, Member.joined_at)
        .join(Member, Member.member_id == User.id)
        .where(Member.workspace_id == access.workspace.id)
        .order_by(Member.joined_at)
    )
    return [
        MemberOut(
            user_id=u.id,
            name=u.name,
            email=u.email,
            role=_role(access.workspace, u.id),
            joined_at=joined_at,
        )
        for u, joined_at in rows
    ]


@router.post("/{workspace_id}/members", status_code=status.HTTP_201_CREATED)
async def add_member(body: MemberIn, access: WorkspaceDep, session: SessionDep) -> MemberOut:
    """Add a registered user by email."""
    access.require_owner()
    user = await session.scalar(select(User).where(User.email == body.email.lower()))
    if user is None:
        raise NotFound("Bu email bilan ro'yxatdan o'tgan foydalanuvchi yo'q")
    already = await session.scalar(
        select(func.count()).where(
            Member.workspace_id == access.workspace.id, Member.member_id == user.id
        )
    )
    if already:
        raise Conflict("Bu foydalanuvchi allaqachon a'zo")
    member = Member(member_id=user.id, workspace_id=access.workspace.id)
    session.add(member)
    await session.commit()
    return MemberOut(
        user_id=user.id,
        name=user.name,
        email=user.email,
        role="member",
        joined_at=member.joined_at,
    )


@router.delete("/{workspace_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(user_id: int, access: WorkspaceDep, session: SessionDep) -> None:
    access.require_owner()
    if user_id == access.workspace.owner_id:
        raise Conflict("Owner'ni workspace'dan chiqarib bo'lmaydi")
    result = await session.execute(
        delete(Member).where(
            Member.workspace_id == access.workspace.id, Member.member_id == user_id
        )
    )
    if result.rowcount == 0:
        raise NotFound("A'zo topilmadi")
    await session.commit()
