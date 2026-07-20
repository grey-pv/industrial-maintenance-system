from repositories import EquipmentRepository, OrderRepository
from models import EquipmentStatus, MaintenanceStatus, MaintenancePriority 
from datetime import datetime


class OrderService:
    
    @staticmethod
    def get_all():
        return OrderRepository.get_all()
    
    
    @staticmethod
    def get_by_id(order_id):
        order = OrderRepository.get_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        return order
    
    
    @staticmethod
    def open_order(data):
        print(f"DATA ANTES: {data}")
        equipment = EquipmentRepository.get_by_id(data['equipment_id'])
        failure = OrderRepository.get_active_by_failure(data['failure_id'])
        
        if not equipment:
            raise ValueError("Equipment not found")
        if equipment.status != EquipmentStatus.ACTIVE:
            raise ValueError("Equipment is not active")
        if failure:
            raise ValueError("Order already exists")
        if 'priority' in data:
            data['priority'] = MaintenancePriority(data['priority'])
        
        data['status'] = MaintenanceStatus.OPEN
        data['opened_at'] = datetime.utcnow()
        
        return OrderRepository.create(data)
    
    
    @staticmethod
    def start_order(order_id):
        order = OrderRepository.get_by_id(order_id)
        if not order:
            raise ValueError("Order does not exist")
        if order.status != MaintenanceStatus.OPEN:
            raise ValueError("Order is not open")   
        
        return OrderRepository.update_status(order_id, MaintenanceStatus.IN_PROGRESS, "started_at", datetime.utcnow())
        
        
    @staticmethod
    def close_order(order_id, notes):
        order = OrderRepository.get_by_id(order_id)
        if not order:
            raise ValueError("Order does not exist")  
        if order.status != MaintenanceStatus.IN_PROGRESS:
            raise ValueError("Order is not in progress")  
        order.notes = notes
        return OrderRepository.update_status(order_id, MaintenanceStatus.CLOSED, "closed_at", datetime.utcnow())
        
    