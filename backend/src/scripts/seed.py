"""
Seed script: creates a default organization, plant, and one user per role.
Run with: python -m src.scripts.seed
"""
import asyncio

from fastapi_users.password import PasswordHelper
from sqlalchemy import select

from src.core.database import async_session_factory
from src.models.organization import Organization
from src.models.plant import Plant
from src.models.user import Role, User

DEFAULT_PASSWORD = "changeme123"
password_helper = PasswordHelper()


async def seed() -> None:
    async with async_session_factory() as session:
        # Organization
        result = await session.execute(select(Organization).limit(1))
        org = result.scalar_one_or_none()
        if not org:
            org = Organization(name="Organización Demo")
            session.add(org)
            await session.flush()

        # Plant
        result = await session.execute(select(Plant).limit(1))
        plant = result.scalar_one_or_none()
        if not plant:
            plant = Plant(
                organization_id=org.id,
                name="Planta Piloto",
                code="PLANTA-01",
            )
            session.add(plant)
            await session.flush()

        # Users
        seed_users = [
            {
                "email": "admin@eam.local",
                "full_name": "Admin EAM",
                "role": Role.administrator,
            },
            {
                "email": "tech@eam.local",
                "full_name": "Técnico EAM",
                "role": Role.technician,
                "plant_id": plant.id,
            },
            {
                "email": "auditor@eam.local",
                "full_name": "Auditor EAM",
                "role": Role.auditor,
            },
        ]

        for data in seed_users:
            existing = await session.execute(
                select(User).where(User.email == data["email"])
            )
            if not existing.scalar_one_or_none():
                user = User(
                    email=data["email"],
                    hashed_password=password_helper.hash(DEFAULT_PASSWORD),
                    full_name=data["full_name"],
                    role=data["role"],
                    plant_id=data.get("plant_id"),
                    is_active=True,
                    is_superuser=data["role"] == Role.administrator,
                    is_verified=True,
                )
                session.add(user)

        await session.commit()
        print("✅ Seed complete.")
        print(f"   Org: {org.name}")
        print(f"   Plant: {plant.name} ({plant.code})")
        print("   Users: admin@eam.local / tech@eam.local / auditor@eam.local")
        print(f"   Password: {DEFAULT_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(seed())
