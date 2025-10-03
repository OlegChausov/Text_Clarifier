from sqlalchemy import Boolean
import uuid
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from Text_Clarifier_app.database import Base



class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    disactivated = Column(Boolean, nullable=False, default=False)
    role = Column(String(30), default="simple_user", nullable=False)

    texts = relationship("Text", back_populates="owner")

    def get_route(self) -> str:
        return f"/user/{self.id}"



class Text(Base):
    __tablename__ = "texts"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(100), nullable=True, default='Без имени')
    autor = Column(String(100), nullable=True, default='Неизвестен')

    query_json_uuid_name = Column(String(36), default=lambda: str(uuid.uuid4()), nullable=True, unique=True)
    answer_json_uuid_name = Column(String(36), nullable=True, unique=True)

    similarity = Column(Float, nullable=True)
    ai_confidence = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(30), default="pending")

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="texts")
