from extensions import db
from datetime import datetime
import enum 
import uuid

class MaintenanceStatus(enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"
    
    
class MaintenancePriority(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"
    
class Order(db.Model):
    __tablename__ = "order"
    
    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    number = db.Column(db.Integer, unique=True, nullable=False)
    equipment_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('equipment.id'), nullable=False)
    failure_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('failure.id'), nullable=False)
    technician = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.Enum(MaintenancePriority, native_enum=False), nullable=False, default=MaintenancePriority.LOW)
    status = db.Column(db.Enum(MaintenanceStatus, native_enum=False), nullable=False, default=MaintenanceStatus.OPEN)
    opened_at = db.Column(db.DateTime, nullable=False)
    started_at = db.Column(db.DateTime, nullable=True)
    closed_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.String(100), nullable=True)
    
    
    