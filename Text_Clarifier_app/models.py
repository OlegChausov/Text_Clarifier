from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from datetime import datetime, timezone
import sqlalchemy as sa
from Text_Clarifier_app.db_base import Base


from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from Text_Clarifier_app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    disactivated = Column(Boolean, nullable=False, default=False)
    role = Column(String, default="simple_user", nullable=False)

    texts = relationship("Text", back_populates="owner")

    def get_route(self) -> str:
        return f"/user/{self.id}"



class Text(Base):
    __tablename__ = "texts"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=True, default='Без имени')
    autor = Column(String, nullable=True, default='Неизвестен')

    query_json_uuid_name = Column(UUID(as_uuid=True), default=uuid.uuid4, nullable=False, unique=True)
    answer_json_uuid_name = Column(UUID(as_uuid=True), nullable=True, unique=True)

    similarity = Column(Float, nullable=True)
    ai_confidence = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    status = Column(String, default="pending")

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="texts")
