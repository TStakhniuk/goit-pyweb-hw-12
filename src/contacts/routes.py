from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.config.db import get_db
from src.contacts.schemas import ContactCreate, ContactUpdate, ContactResponse
from src.contacts.repository import ContactRepository
from src.auth.models import User
from src.auth.schemas import RoleEnum
from src.auth.services import RoleChecker

router = APIRouter()


@router.get("/", response_model=List[ContactResponse])
async def get_contacts(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    return await repo.get_contacts(user_id=current_user.id, skip=skip, limit=limit)


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    contact = await repo.get_contact(contact_id, user_id=current_user.id)
    if not contact:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return contact


@router.post("/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(
    contact: ContactCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    return await repo.create_contact(contact, user_id=current_user.id)


@router.put("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: int,
    contact: ContactUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    updated = await repo.update_contact(contact_id, contact, user_id=current_user.id)
    if not updated:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return updated


@router.delete("/{contact_id}", response_model=ContactResponse)
async def delete_contact(
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    deleted = await repo.delete_contact(contact_id, user_id=current_user.id)
    if not deleted:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return deleted


@router.get("/search/", response_model=List[ContactResponse])
async def search_contacts(
    query: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    return await repo.search_contacts(query=query, user_id=current_user.id, skip=skip, limit=limit)


@router.get("/birthdays/", response_model=List[ContactResponse])
async def upcoming_birthdays(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleEnum.ADMIN, RoleEnum.USER]))
):
    repo = ContactRepository(db)
    return await repo.upcoming_birthdays(user_id=current_user.id)
