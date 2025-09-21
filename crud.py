import asyncio
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from db import AsyncSessionFactory, engine, Base
from model import User, Role, Message


async def init_db() -> None:
    """Create tables (for demo). In production use Alembic."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


async def create_user(username: str, email: Optional[str] = None, role_names: Optional[List[str]] = None) -> User:
    """Create a user with optional roles."""
    async with AsyncSessionFactory() as session:
        async with session.begin():
            user = User(username=username, email=email)

            if role_names:
                roles = []
                for rn in set(role_names):
                    q = select(Role).where(Role.name == rn)
                    res = await session.execute(q)
                    role = res.scalars().first()
                    if role is None:
                        role = Role(name=rn)
                        session.add(role)
                    roles.append(role)
                user.roles = roles

            session.add(user)
        return user


async def get_user_with_messages(user_id: int) -> Optional[User]:
    """Fetch a user and their messages."""
    async with AsyncSessionFactory() as session:
        q = (
            select(User)
            .where(User.id == user_id)
            .options(joinedload(User.messages), joinedload(User.roles))
        )
        res = await session.execute(q)
        return res.scalars().first()


async def send_message(author_id: int, content: str) -> Message:
    """Send a message from a user."""
    async with AsyncSessionFactory() as session:
        async with session.begin():
            msg = Message(author_id=author_id, content=content)
            session.add(msg)
        return msg


async def list_messages(limit: int = 50) -> List[Message]:
    """List messages with authors."""
    async with AsyncSessionFactory() as session:
        q = (
            select(Message)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .options(joinedload(Message.author))
        )
        res = await session.execute(q)
        return res.scalars().all()


async def delete_user(user_id: int) -> bool:
    """Delete a user and cascade messages."""
    async with AsyncSessionFactory() as session:
        async with session.begin():
            q = select(User).where(User.id == user_id)
            res = await session.execute(q)
            user = res.scalars().first()
            if not user:
                return False
            await session.delete(user)
        return True
