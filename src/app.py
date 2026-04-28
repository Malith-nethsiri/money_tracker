from fastapi import FastAPI, HTTPException, Depends
import fastapi_users
from sqlalchemy import select
from .schema import Accountread, Money, Accountcreate, UserRead, UserCreate, UserUpdate
from .db import Account_db, get_async_session, Money_db
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from uuid import UUID
from src.users import current_active_user, fastapi_users, auth_backend



@asynccontextmanager
async def runtime(app: FastAPI):
     yield

app = FastAPI(lifespan=runtime)

app.include_router(fastapi_users.get_auth_router(auth_backend), prefix="/auth/JWT", tags=["auth"])
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix= "/auth", tags=["auth"])
app.include_router(fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_verify_router(UserRead), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate), prefix="/users", tags=["users"])


@app.post("/accounts/", response_model=Accountread)
async def create_account(account: Accountcreate, accsession: AsyncSession = Depends(get_async_session)):
    
    new_account = Account_db(name=account.name, balance=account.balance)
    
    accsession.add(new_account)
    await accsession.commit()
    await accsession.refresh(new_account)
    
    return new_account


@app.get("/accounts/{account_id}", response_model=Accountread)
async def read_account(account_id: UUID, accsession: AsyncSession = Depends(get_async_session)):
    account = await accsession.get(Account_db, account_id )
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    elif account.balance == 0:
        raise HTTPException(status_code=200, detail="Account balance is zero")

    return account


@app.get("/accounts/",response_model=list[Accountread])
async def read_accounts(accsession: AsyncSession = Depends(get_async_session)):
    result = await accsession.execute(select(Account_db))
    accounts = result.scalars().all()
    if not accounts:
        raise HTTPException(status_code=404, detail="No accounts found")
    return accounts 

@app.delete("/accounts/{account_id}")
async def delete_account(account_id: UUID, accsession: AsyncSession = Depends(get_async_session)):
    account = await accsession.get(Account_db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    await accsession.delete(account)
    await accsession.commit()
    
    return {"detail": "Account deleted successfully"}