from datetime import date, timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session

from src.entity.models import Contact, User
from src.schemas.contact import ContactCreate, ContactUpdate


def get_contacts(
    db: Session,
    user: User,
    skip: int = 0,
    limit: int = 100,
    search: str | None = None,
) -> list[Contact]:
    query = db.query(Contact).filter(Contact.user_id == user.id)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Contact.first_name.ilike(search_pattern),
                Contact.last_name.ilike(search_pattern),
                Contact.email.ilike(search_pattern),
            )
        )

    return query.offset(skip).limit(limit).all()


def get_contact(contact_id: int, db: Session, user: User) -> Contact | None:
    return (
        db.query(Contact)
        .filter(Contact.id == contact_id, Contact.user_id == user.id)
        .first()
    )


def create_contact(body: ContactCreate, db: Session, user: User) -> Contact:
    contact = Contact(**body.model_dump(), user_id=user.id)
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def update_contact(
    contact_id: int,
    body: ContactUpdate,
    db: Session,
    user: User,
) -> Contact | None:
    contact = get_contact(contact_id, db, user)

    if contact is None:
        return None

    for key, value in body.model_dump().items():
        setattr(contact, key, value)

    db.commit()
    db.refresh(contact)
    return contact


def remove_contact(contact_id: int, db: Session, user: User) -> Contact | None:
    contact = get_contact(contact_id, db, user)

    if contact is None:
        return None

    db.delete(contact)
    db.commit()
    return contact


def get_upcoming_birthdays(db: Session, user: User) -> list[Contact]:
    today = date.today()
    end_date = today + timedelta(days=7)

    contacts = db.query(Contact).filter(Contact.user_id == user.id).all()
    result = []

    for contact in contacts:
        birthday_this_year = contact.birthday.replace(year=today.year)

        if birthday_this_year < today:
            birthday_this_year = birthday_this_year.replace(year=today.year + 1)

        if today <= birthday_this_year <= end_date:
            result.append(contact)

    return result
