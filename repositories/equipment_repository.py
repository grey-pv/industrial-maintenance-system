from extensions import db
from models import Equipment


class EquipmentRepository:
    
    @staticmethod
    def get_all():
        return Equipment.query.all()
    
    @staticmethod
    def get_by_id(equipment_id):
        return Equipment.query.get(equipment_id)
    
    @staticmethod
    def get_by_code(equipment_code):
        return Equipment.query.filter_by(code=equipment_code).first()
    
    @staticmethod
    def create(data):
        equipment = Equipment(**data)
        try:
            db.session.add(equipment)
            db.session.commit()
            return equipment
        except Exception:
            db.session.rollback()
            raise
        
    @staticmethod
    def update(equipment_id, data):
        
        equipment = Equipment.query.get(equipment_id)
        if not equipment:
            return None
        
        for key, value in data.items():
            setattr(equipment, key, value)
            
        db.session.commit()
        return equipment
    