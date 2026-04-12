import datetime
import enum

from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    ForeignKey,
    Text,
    DateTime,
    Float,
    UniqueConstraint,
    SmallInteger
)
from sqlalchemy.sql import func


class QuestionType(enum.Enum):
    TRUTH = 'ПРАВДА'
    FAKE = 'ФЕЙК'
    MISCONCEPTION = 'ЗАБЛУЖДЕНИЕ'
    PARTIAL_TRUTH = 'ЧАСТИЧНАЯ ПРАВДА'
    NO_DATA = 'НЕТ ДАННЫХ'
    ERROR = 'ОШИБКА'
    

class Model(DeclarativeBase):
    ...
    

class User(Model):
    __tablename__ = 'dike_user'

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    # chosen_character = mapped_column(ForeignKey('characters.id', ondelete='CASCADE', use_alter=True), nullable=True)
    
    # chosen = relationship('Character', foreign_keys=[chosen_character], lazy='selectin', post_update=True)
    # characters = relationship('Character', back_populates='user', foreign_keys='Character.user_id', lazy='selectin')
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Question(Model):
    __tablename__ = 'question'
    
    question_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    expert_response: Mapped[str] = mapped_column(Text, nullable=False)
    question_category_id: Mapped[int] = mapped_column(ForeignKey('news_type.question_category_id', ondelete='CASCADE'), index=True, nullable=False)
    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Source(Model):
    __tablename__ = 'source'
    
    source_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("question.question_id", ondelete='CASCADE'), index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    link: Mapped[str] = mapped_column(Text, nullable=False)
    source_level: Mapped[int] = mapped_column(SmallInteger, nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class History(Model):
    __tablename__ = 'history'
    
    history_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("dike_user.user_id", ondelete='CASCADE'), index=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("question.question_id", ondelete='CASCADE'), index=True)
    
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        UniqueConstraint('user_id', 'question_id', name='user_question_unique'),
    )


class NewsTypes(Model):
    __tablename__ = 'news_type'
    
    question_category_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[QuestionType] = mapped_column(ENUM(QuestionType), nullable=False, unique=True)