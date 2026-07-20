from extensions import db
from datetime import datetime
import enum
import uuid


class EquipmentStatus(enum.Enum):
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    STOPPED = "stopped"
    
    
class Equipment(db.Model):
    __tablename__ = "equipment"
    
    id = db.Column(db.UUID(as_uuid=True),primary_key=True, default=uuid.uuid4)
    code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    manufacturer = db.Column(db.String(100), nullable=True)
    model = db.Column(db.String(100), nullable=True)
    sector = db.Column(db.String(100), nullable=False)
    installed_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Enum(EquipmentStatus, native_enum=False), nullable=False, default=EquipmentStatus.ACTIVE)