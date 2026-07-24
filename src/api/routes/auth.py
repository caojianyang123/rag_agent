from datetime import datetime, timedelta
from typing import Optional
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from ..schemas import UserCreate, Token
from ...database import crud
from ...database.connection import get_db_async
from ...config.settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    async for db in get_db_async():
        user = await asyncio.to_thread(crud.get_user_by_username, db, username=username)
        if user is None:
            raise credentials_exception
        return user


@router.post("/register", response_model=dict)
async def register(user: UserCreate):
    async for db in get_db_async():
        existing_user = await asyncio.to_thread(crud.get_user_by_username, db, user.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")

        existing_email = await asyncio.to_thread(crud.get_user_by_email, db, user.email)
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already registered")

        await asyncio.to_thread(crud.create_user, db, user.username, user.email, user.password)
        return {"message": "User created successfully"}


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    async for db in get_db_async():
        user = await asyncio.to_thread(crud.get_user_by_username, db, form_data.username)
        if not user or not await asyncio.to_thread(crud.verify_password, form_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

            access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
            access_token = create_access_token(
                data={"sub": user.username}, expires_delta=access_token_expires
            )
            return {"access_token": access_token, "token_type": "bearer"}

        access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        return {"access_token": access_token, "token_type": "bearer"}