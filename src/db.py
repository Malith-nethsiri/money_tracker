from collections.abc import AsyncGenerator, Mapping
from datetime import datetime, timezone
import uuid
import os
from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, relationship, mapped_column
from sqlalchemy import UUID
from dotenv import load_dotenv
from fastapi_users.db import (
    SQLAlchemyBaseUserTable,
    SQLAlchemyUserDatabase,
    SQLAlchemyBaseUserTableUUID,
)


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL is None:
    raise ValueError("DATABASE_URL not found in environment variables")


class Base(DeclarativeBase):
    pass


class Account_db(Base):
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(nullable=False)
    balance: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # because accouns db holds the forign key it is the child and user is the parent, so we put the foreign key in accounts and not in users
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    user = relationship("User_db", back_populates="accounts")
    money :Mapped[list["Money_db"]] = relationship("Money_db", back_populates="accounts", cascade="all, delete-orphan")


class User_db(SQLAlchemyBaseUserTableUUID, Base):
    __tablename__ = "users"

    username: Mapped[str] = mapped_column(
        String, unique=True, index=True, nullable=False
    )

    # we are keeping cascade delete-orphan because if we delete the user we want to delete the account
    accounts :Mapped[list["Account_db"]] = relationship("Account_db", back_populates="user", cascade="all, delete-orphan")



class Money_db(Base):
    __tablename__ = "money"

    # links the account , put positive to deposit(+) and negative(-) to withdraw

    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )

    transactional_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        default=uuid.uuid4,
        unique=True,
        nullable=False,
        primary_key=True,
    )
    transactional_amount: Mapped[int] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    accounts = relationship("Account_db", back_populates="money")


engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)


# async def init_db():
#     try:
#         async with engine.begin() as conn:
#             await conn.run_sync(Base.metadata.create_all, checkfirst=True)
#     except Exception as e:
#         print(f"Error initializing database: {e}")


# get_async_session: Gives your API routes a key to enter the house and move the furniture around (data).


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase[User_db, uuid.UUID](session, User_db)