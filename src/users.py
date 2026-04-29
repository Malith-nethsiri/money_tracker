import os
import uuid
from typing import Optional
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin 
from fastapi_users.db import SQLAlchemyUserDatabase
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from dotenv import load_dotenv
from fastapi_users.db import SQLAlchemyUserDatabase
from src.db import User_db, get_user_db


load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY","default_secret_key_for development")

class UserManager(UUIDIDMixin, BaseUserManager[User_db, uuid.UUID]):
    reset_password_token_secret = SECRET_KEY
    verification_token_secret = SECRET_KEY  

    async def on_after_register(self, user: User_db, request: Optional[Request] = None):
        print(f"User {user.id} has registered.")
        
    async def on_after_forgot_password(self, user: User_db, token: str, request: Optional[Request] = None):
        print(f"User {user.id} has forgot their password. Reset token: {token}")
    
    async def on_after_request_verify(self, user: User_db, token: str, request: Optional[Request] = None):
        print(f"Verification requested for user {user.id}. Verification token: {token}")
    

async def get_user_manager(user_db: SQLAlchemyUserDatabase[User_db, uuid.UUID] = Depends(get_user_db)):
    yield UserManager(user_db)


bearer_transport = BearerTransport(tokenUrl= "/auth/JWT/login")

def get_jwt_strategy() -> JWTStrategy[User_db, uuid.UUID]:
    return JWTStrategy(secret=SECRET_KEY, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
    name="JWT",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,)

fastapi_users = FastAPIUsers[User_db, uuid.UUID](
    get_user_manager=get_user_manager,
    auth_backends=[auth_backend],
)
current_active_user = fastapi_users.current_user(active=True)
