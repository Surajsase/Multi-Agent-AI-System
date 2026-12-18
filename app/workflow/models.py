import uuid
from sqlalchemy import Column, String, JSON, ForeignKey, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base

class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(String)
    # A JSON structure defining steps and agent assignments
    definition = Column(JSON, nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    
    # Webhook triggers
    webhook_secret = Column(String(100), unique=True, index=True, nullable=True)
    webhook_enabled = Column(Boolean, default=False)
    
    # Cron scheduling
    cron_schedule = Column(String(50), nullable=True)
    is_scheduled = Column(Boolean, default=False)
    
    # Email notification after each scheduled run
    notify_email = Column(String(255), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", backref="workflows")

class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(255), unique=True, index=True, nullable=False)
    original_task = Column(String, nullable=False)
    final_status = Column(String(50), nullable=False) # e.g., COMPLETED, FAILED, PARTIAL_SUCCESS
    dag_state = Column(JSON, nullable=False) # The final state of all subtasks
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), onupdate=func.now())

class CustomTemplate(Base):
    __tablename__ = "custom_templates"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(String)
    definition = Column(JSON, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", backref="custom_templates")
