from repositories import FailureRepository
from models import EquipmentStatus, FailureCriticality
from repositories import EquipmentRepository

class FailureService:
    
    @staticmethod
    def create(data):
        equipment = EquipmentRepository.get_by_id(data['equipment_id'])
        if not equipment:
            raise ValueError("Equipment does not exist")
        if equipment.status != EquipmentStatus.ACTIVE:
            raise ValueError("Equipment is not active")
        if 'criticality' in data:
            data['criticality'] = FailureCriticality(data['criticality'])
        
        return FailureRepository.create(data)
    
    @staticmethod
    def get_all():
        return FailureRepository.get_all()
    
    @staticmethod
    def get_by_equipment(equipment_id):
        return FailureRepository.get_by_equipment(equipment_id)
        
        