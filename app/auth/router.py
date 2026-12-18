from datetime import timedelta
from typing import List
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from config import settings
from app.auth import schemas, service, models
from app.common.security import verify_password, create_access_token
from app.common.exceptions import CredentialsException
from app.common.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication & Users"])
projects_router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    return await service.create_user(db, user_in)

@router.post("/login", response_model=schemas.Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await service.get_user_by_email(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise CredentialsException()
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UserResponse)
async def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

@projects_router.post("", response_model=schemas.ProjectResponse, status_code=status.HTTP_201_CREATED)
@projects_router.post("/", response_model=schemas.ProjectResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_project(project_in: schemas.ProjectCreate, db: AsyncSession = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return await service.create_project(db, project_in, current_user.id)

@projects_router.get("", response_model=List[schemas.ProjectResponse])
@projects_router.get("/", response_model=List[schemas.ProjectResponse], include_in_schema=False)
async def list_projects(db: AsyncSession = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return await service.get_user_projects(db, current_user.id)
