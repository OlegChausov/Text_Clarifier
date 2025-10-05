from sqlalchemy import Boolean
import uuid
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from Text_Clarifier_app.database import Base
from sqlalchemy import Text



class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    disactivated = Column(Boolean, nullable=False, default=False)

    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False, default=1)
    role = relationship("Role", back_populates="users")

    texts = relationship("Text", back_populates="owner")

    def get_route(self) -> str:
        return f"/user/{self.id}"




class Text(Base):
    __tablename__ = "texts"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(100), nullable=True, default='Без имени')
    autor = Column(String(100), nullable=True, default='Неизвестен')
    content = Column(Text, nullable=True)


    query_json_uuid_name = Column(String(36), default=lambda: str(uuid.uuid4()), nullable=True, unique=True)
    answer_json_uuid_name = Column(String(36), nullable=True, unique=True)

    similarity = Column(Float, nullable=True)
    ai_confidence = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(30), default="pending")

    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    owner = relationship("User", back_populates="texts")



class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)

    users = relationship("User", back_populates="role")
    permissions = relationship("RolePermission", back_populates="role")



class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True)
    code = Column(String(50), unique=True, nullable=False)  # e.g. "edit_similarity"
    description = Column(String(255), nullable=True)

    roles = relationship("RolePermission", back_populates="permission")



class RolePermission(Base):
    __tablename__ = "role_permissions"

    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id"))
    permission_id = Column(Integer, ForeignKey("permissions.id"))
    enabled = Column(Boolean, default=False)

    role = relationship("Role", back_populates="permissions")
    permission = relationship("Permission", back_populates="roles")

