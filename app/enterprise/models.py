import uuid
from sqlalchemy import Column, String, Float, JSON, ForeignKey, DateTime, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from database import Base

class Tenant(Base):
    """Multi-Tenancy root table."""
    __tablename__ = "tenants"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AgentMarketplace(Base):
    """Registry of published agents."""
    __tablename__ = "agent_marketplace"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(String)
    version = Column(String(50))
    is_public = Column(Boolean, default=False)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    pricing_model = Column(String(50), default="free")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AuditLog(Base):
    """Immutable audit tracking for compliance."""
    __tablename__ = "audit_logs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    action = Column(String(255), nullable=False)
    resource = Column(String(255))
    metadata_json = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class CostTracking(Base):
    """Token and execution cost monitoring per tenant."""
    __tablename__ = "cost_tracking"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    workflow_id = Column(UUID(as_uuid=True)) # Logical link to WorkflowExecution
    llm_tokens = Column(Integer, default=0)
    compute_time_seconds = Column(Float, default=0.0)
    estimated_cost_usd = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class UsageAnalytics(Base):
    """Aggregated usage metrics."""
    __tablename__ = "usage_analytics"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
