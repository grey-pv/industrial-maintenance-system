from extensions import db
from datetime import datetime
import enum
import uuid

class FailureCriticality(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    
class Failure(db.Model):
    __tablename__ = "failure"
    
    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    equipment_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('equipment.id'), nullable=False)
    occurred_at = db.Column(db.DateTime, nullable=False)
    description = db.Column(db.String(100), nullable=False)
    criticality = db.Column(db.Enum(FailureCriticality, native_enum=False), nullable=False, default=FailureCriticality.LOW)
    failure_type = db.Column(db.String(100), nullable=False)    