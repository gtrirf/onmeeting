"""Chats over the workspace's meetings and documents, with spoken answers.
Each chat belongs to one user; nobody else sees it."""

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from onmeeting.api.deps import SessionDep, WorkspaceDep
from onmeeting.core.errors import NotFound
from onmeeting.graphs.assistant import ask
from onmeeting.integrations.zehn import zehn_client
from onmeeting.models import Chat, ChatMessage
from onmeeting.services.chat import guess_language, plain_text

router = APIRouter(prefix="/api/workspaces/{workspace_id}/chats", tags=["chat"])

TITLE_CHARS = 60


class QuestionIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ChatOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    citations: list[dict[str, Any]]
    created_at: datetime


class StartedChatOut(BaseModel):
    chat: ChatOut
    reply: MessageOut


def _chat_out(chat: Chat) -> ChatOut:
    return ChatOut(
        id=chat.id, title=chat.title, created_at=chat.created_at, updated_at=chat.updated_at
    )


def _message_out(message: ChatMessage) -> MessageOut:
    return MessageOut(
        id=message.id,
        role=message.role,
        content=message.content,
        citations=message.citations,
        created_at=message.created_at,
    )


def _title(question: str) -> str:
    text = " ".join(question.split())
    return text if len(text) <= TITLE_CHARS else f"{text[: TITLE_CHARS - 1]}…"


async def _get(session: SessionDep, access: WorkspaceDep, chat_id: int) -> Chat:
    chat = await session.get(Chat, chat_id)
    if chat is None or chat.workspace_id != access.workspace.id or chat.user_id != access.user.id:
        raise NotFound("Chat topilmadi")
    return chat


async def _answer(session: SessionDep, chat: Chat, question: str) -> ChatMessage:
    async with zehn_client() as ai:
        return await ask(session, ai, chat=chat, question=question.strip())


@router.get("")
async def list_chats(access: WorkspaceDep, session: SessionDep) -> list[ChatOut]:
    chats = await session.scalars(
        select(Chat)
        .where(Chat.workspace_id == access.workspace.id, Chat.user_id == access.user.id)
        .order_by(Chat.updated_at.desc())
    )
    return [_chat_out(c) for c in chats]


@router.post("", status_code=status.HTTP_201_CREATED)
async def start_chat(body: QuestionIn, access: WorkspaceDep, session: SessionDep) -> StartedChatOut:
    """Open a new chat with its first question."""
    chat = Chat(
        workspace_id=access.workspace.id, user_id=access.user.id, title=_title(body.question)
    )
    session.add(chat)
    await session.flush()
    reply = await _answer(session, chat, body.question)
    return StartedChatOut(chat=_chat_out(chat), reply=_message_out(reply))


@router.get("/{chat_id}/messages")
async def list_messages(
    chat_id: int, access: WorkspaceDep, session: SessionDep
) -> list[MessageOut]:
    chat = await _get(session, access, chat_id)
    messages = await session.scalars(
        select(ChatMessage).where(ChatMessage.chat_id == chat.id).order_by(ChatMessage.id)
    )
    return [_message_out(m) for m in messages]


@router.post("/{chat_id}/messages", status_code=status.HTTP_201_CREATED)
async def send(
    chat_id: int, body: QuestionIn, access: WorkspaceDep, session: SessionDep
) -> MessageOut:
    chat = await _get(session, access, chat_id)
    return _message_out(await _answer(session, chat, body.question))


@router.post("/{chat_id}/messages/{message_id}/speech")
async def speak(
    chat_id: int, message_id: int, access: WorkspaceDep, session: SessionDep
) -> Response:
    """Read an answer aloud (FR-AST-007)."""
    chat = await _get(session, access, chat_id)
    message = await session.get(ChatMessage, message_id)
    if message is None or message.chat_id != chat.id or message.role != "assistant":
        raise NotFound("Javob topilmadi")
    async with zehn_client() as ai:
        text = plain_text(message.content)
        audio = await ai.speak(text, language=guess_language(text))
    return Response(audio, media_type="audio/mpeg")


@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(chat_id: int, access: WorkspaceDep, session: SessionDep) -> None:
    chat = await _get(session, access, chat_id)
    await session.delete(chat)
    await session.commit()
