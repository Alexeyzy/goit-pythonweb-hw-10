from passlib.context import CryptContext
from sqlalchemy.orm import Session

from src.entity.models import User
from src.schemas.user import UserCreate

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def get_user_by_email(email: str, db: Session) -> User | None:
    return db.query(User).filter(User.email == email).first()


def create_user(body: UserCreate, db: Session) -> User:
    user = User(
        username=body.username,
        email=body.email,
        password=get_password_hash(body.password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def confirmed_email(email: str, db: Session) -> None:
    user = get_user_by_email(email, db)

    if user:
        user.confirmed = True
        db.commit()


def update_avatar(email: str, avatar_url: str, db: Session) -> User | None:
    user = get_user_by_email(email, db)

    if user:
        user.avatar = avatar_url
        db.commit()
        db.refresh(user)

    return user