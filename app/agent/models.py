import uuid
from sqlalchemy import Column, String, JSON, ForeignKey, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base

class Agent(Base):
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(String)
    model_name = Column(String(100), nullable=False)
    system_prompt = Column(String, nullable=False)
    capabilities = Column(JSON, default=list) # e.g. ["web_search", "code_execution"]
    memory_enabled = Column(Boolean, default=False)
    status = Column(String(50), default="active")
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", backref="agents")

class DebateHistory(Base):
    __tablename__ = "debate_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    topic = Column(String, nullable=False)
    agent_ids = Column(JSON, default=list)
    transcript = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="debates")
