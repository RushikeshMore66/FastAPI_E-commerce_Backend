import asyncio
import logging
from app.db.session import async_session_maker
from app.core.config import settings
from app.core.security import get_password_hash
from app.models.user import User, Role

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def seed_data():
    async with async_session_maker() as session:
        # Create Admin Role
        admin_role = Role(name="Admin", description="Super Administrator")
        session.add(admin_role)
        await session.commit()
        await session.refresh(admin_role)
        
        # Create Customer Role
        customer_role = Role(name="Customer", description="Standard User")
        session.add(customer_role)
        await session.commit()

        # Create Superuser
        superuser = User(
            email=settings.FIRST_SUPERUSER,
            hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
            full_name="Admin User",
            is_active=True,
            is_superuser=True,
            role_id=admin_role.id
        )
        session.add(superuser)
        await session.commit()
        
        logger.info("Database successfully seeded with Initial Roles and Superuser.")

def main():
    logger.info("Seeding data...")
    asyncio.run(seed_data())
    logger.info("Seeding finished.")

if __name__ == "__main__":
    main()
