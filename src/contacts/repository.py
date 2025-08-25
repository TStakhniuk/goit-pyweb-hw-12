from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from sqlalchemy import select, extract
from typing import List

from src.contacts.models import Contact
from src.contacts.schemas import ContactCreate, ContactUpdate


class ContactRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_contacts(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Contact]:
        query = select(Contact).where(Contact.user_id == user_id).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_contact(self, contact_id: int, user_id: int) -> Contact | None:
        query = select(Contact).where(Contact.id == contact_id, Contact.user_id == user_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def create_contact(self, contact: ContactCreate, user_id: int) -> Contact:
        new_contact = Contact(**contact.model_dump(), user_id=user_id)
        self.session.add(new_contact)
        await self.session.commit()
        await self.session.refresh(new_contact)  # Get ID from database
        return new_contact

    async def update_contact(self, contact_id: int, contact: ContactUpdate, user_id: int) -> Contact | None:
        existing_contact = await self.get_contact(contact_id, user_id)
        if not existing_contact:
            return None
        for key, value in contact.model_dump().items():
            setattr(existing_contact, key, value)
        await self.session.commit()
        await self.session.refresh(existing_contact)
        return existing_contact

    async def delete_contact(self, contact_id: int, user_id: int) -> Contact | None:
        existing_contact = await self.get_contact(contact_id, user_id)
        if not existing_contact:
            return None
        await self.session.delete(existing_contact)
        await self.session.commit()
        return existing_contact

    async def search_contacts(self, query: str, user_id: int, skip: int = 0, limit: int = 100) -> List[Contact]:
        q = (
            select(Contact)
            .where(
                Contact.user_id == user_id,
                (Contact.first_name.ilike(f"%{query}%")) |
                (Contact.last_name.ilike(f"%{query}%")) |
                (Contact.email.ilike(f"%{query}%"))
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(q)
        return result.scalars().all()

    async def upcoming_birthdays(self, user_id: int) -> List[Contact]:
        today = datetime.today().date()
        week_later = today + timedelta(days=6)

        today_month, today_day = today.month, today.day
        week_later_month, week_later_day = week_later.month, week_later.day

        if today_month == week_later_month:
            # week within one month
            query = select(Contact).where(
                Contact.user_id == user_id,
                (extract("month", Contact.birthday) == today_month) &
                (extract("day", Contact.birthday).between(today_day, week_later_day))
            )
        else:
            # week moves to next month/year
            query = select(Contact).where(
                Contact.user_id == user_id,
                ((extract("month", Contact.birthday) == today_month) & (extract("day", Contact.birthday) >= today_day)) |
                ((extract("month", Contact.birthday) == week_later_month) & (extract("day", Contact.birthday) <= week_later_day))
            )

        result = await self.session.execute(query)
        return result.scalars().all()