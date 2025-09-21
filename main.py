import asyncio
from sqlalchemy import select
from sqlalchemy.orm import joinedload 

from crud import (
    init_db,
    create_user,
    send_message,
    list_messages,
    get_user_with_messages,
    delete_user,
)
from db import AsyncSessionFactory
from model import Role


async def demo():
    await init_db()

    # Create users
    alice = await create_user("alice", "alice@example.com", role_names=["admin", "user"])
    bob = await create_user("bob", "bob@example.com", role_names=["user"])

    print("Users created:", alice, bob)

    # Send messages
    await send_message(alice.id, "Hello from Alice!")
    await send_message(bob.id, "Hey, Bob here.")
    await send_message(alice.id, "Another message from Alice.")

    # List messages
    msgs = await list_messages(limit=10)
    print("Recent messages:")
    for m in msgs:
        print(" ", m, "author->", m.author.username)

    # Fetch user with messages
    loaded_alice = await get_user_with_messages(alice.id)
    print(f"Alice has {len(loaded_alice.messages)} messages")

    # Delete Bob
    deleted = await delete_user(bob.id)
    print("Deleted Bob:", deleted)

    # Show roles
    async with AsyncSessionFactory() as sess:
        q = select(Role).options(joinedload(Role.users))
        res = await sess.execute(q)
        for role in res.unique().scalars().all():
            print("Role:", role.name, "users:", [u.username for u in role.users])


if __name__ == "__main__":
    asyncio.run(demo())
