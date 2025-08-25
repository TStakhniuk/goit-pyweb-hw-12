from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.auth.models import User, Role
from src.auth.schemas import UserCreate, RoleEnum
from src.auth.pass_utils import get_password_hash


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_user(self, user_data: UserCreate) -> User:
        hashed_password = get_password_hash(user_data.password)
        user_role = await RoleRepository(self.session).get_role_by_name(RoleEnum.USER)
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            role_id=user_role.id
        )
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)
        return new_user

    async def get_user_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> User | None:
        result = await self.session.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()


class RoleRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_role_by_name(self, name: RoleEnum) -> Role | None:
        result = await self.session.execute(select(Role).where(Role.name == name.value))
        return result.scalar_one_or_none()

