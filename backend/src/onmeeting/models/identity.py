"""Users, workspaces and membership (`user`, `workspace`, `member`)."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from onmeeting.core.db import Base, CreatedAtMixin, IdMixin, utcnow


class User(IdMixin, CreatedAtMixin, Base):
    __tablename__ = "user"

    email: Mapped[str] = mapped_column(String(320), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    # Argon2 hash, never the plain password.
    password: Mapped[str] = mapped_column(String(255))


class Workspace(IdMixin, CreatedAtMixin, Base):
    __tablename__ = "workspace"

    name: Mapped[str] = mapped_column(String(200))
    # The single Owner (ADR-0010). Every other member is a Member.
    owner_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("user.id"))


class Member(IdMixin, Base):
    __tablename__ = "member"
    __table_args__ = (UniqueConstraint("member_id", "workspace_id"),)

    member_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("user.id", ondelete="CASCADE"), index=True
    )
    workspace_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("workspace.id", ondelete="CASCADE"), index=True
    )
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
