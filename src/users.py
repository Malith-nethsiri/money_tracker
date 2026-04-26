import uuid
from typing import optional
from fastapi import Depends, Request
from fastapi_users import 
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
 