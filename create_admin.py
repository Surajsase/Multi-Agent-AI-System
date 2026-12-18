"""
Run this once to seed the default admin user into the database.
Usage: python create_admin.py
"""

import asyncio
from database import engine, Base, AsyncSessionLocal
from app.auth.models import User, Project
from app.common.security import get_password_hash
import uuid

# ── Change these if you want ──────────────────────────────────────
ADMIN_EMAIL    = "admin@nexus.ai"
ADMIN_PASSWORD = "admin123"
ADMIN_NAME     = "Admin"
# ─────────────────────────────────────────────────────────────────

async def seed():
    # Ensure all tables exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        from sqlalchemy.future import select

        # Check if user already exists
        result = await db.execute(select(User).where(User.email == ADMIN_EMAIL))
        existing = result.scalars().first()

        if existing:
            print(f"✅ User '{ADMIN_EMAIL}' already exists. Nothing to do.")
            return

        user = User(
            id=uuid.uuid4(),
            email=ADMIN_EMAIL,
            full_name=ADMIN_NAME,
            hashed_password=get_password_hash(ADMIN_PASSWORD),
            is_active=True,
            is_superuser=True,
        )
        db.add(user)
        await db.commit()
        print(f"✅ Admin user created!")
        print(f"   Email   : {ADMIN_EMAIL}")
        print(f"   Password: {ADMIN_PASSWORD}")

if __name__ == "__main__":
    asyncio.run(seed())
