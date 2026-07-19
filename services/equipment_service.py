from repositories import EquipmentRepository

class EquipmentService:
    
    @staticmethod
    def create(data):
        if EquipmentRepository.get_by_code(data['code']):
            raise ValueError("Equipment already exists")
        return EquipmentRepository.create(data)
    
    @staticmethod
    def get_all():
        return EquipmentRepository.get_all()
    
    @staticmethod
    def get_by_id(equipment_id):
        equipment = EquipmentRepository.get_by_id(equipment_id)
        if not equipment:
            raise ValueError("Equipment not found")
        return equipment
    
    @staticmethod
    def update(equipment_id, data):
        equipment = EquipmentRepository.get_by_id(equipment_id)
        if not equipment:
            raise ValueError("Equipment not found")
        return EquipmentRepository.update(equipment_id, data)
        