from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text, ForeignKey, DateTime, Boolean


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)

    google_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str] = mapped_column(String(50), default="user")
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # ----- Связи -----

    # Гайды, написанные пользователем
    guides = relationship(
        "Guide",
        back_populates="author",
        foreign_keys="Guide.author_id",
        cascade="all, delete-orphan"
    )

    # Гайды, которые он подтверждал
    guides_verified = relationship(
        "Guide",
        back_populates="verified_by",
        foreign_keys="Guide.verified_by_id",
        cascade="all"
    )

    # Комментарии пользователя
    comments = relationship(
        "Comment",
        back_populates="author",
        cascade="all, delete-orphan"
    )


class Guide(Base):
    __tablename__ = "guides"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(500))

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Автор
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    author = relationship(
        "User",
        back_populates="guides",
        foreign_keys=[author_id]
    )

    # Верификация
    verified_by_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    verified_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    verified_by = relationship(
        "User",
        back_populates="guides_verified",
        foreign_keys=[verified_by_id]
    )

    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Комментарии к гайду
    comments = relationship(
        "Comment",
        back_populates="guide",
        cascade="all, delete-orphan"
    )


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    guide_id: Mapped[int] = mapped_column(ForeignKey("guides.id"), nullable=False)

    author = relationship("User", back_populates="comments")
    guide = relationship("Guide", back_populates="comments")
