from extensions import db   
from models import Order
from models import MaintenanceStatus

class OrderRepository:
    
    @staticmethod
    def get_all():
        return Order.query.all()
    
    @staticmethod
    def get_by_id(order_id):
        return Order.query.get(order_id)
    
    @staticmethod
    def get_by_equipment(equipment_id):
        return Order.query.filter_by(equipment_id=equipment_id).all()
    
    @staticmethod
    def get_active_by_failure(failure_id):
        return Order.query.filter(
            Order.failure_id == failure_id,
            Order.status != MaintenanceStatus.CLOSED
            ).first()
                
            
    @staticmethod
    def create(data):
        order = Order(**data)
        try:
            db.session.add(order)
            db.session.commit()
            return order
        except Exception:
            db.session.rollback()
            raise
    
    @staticmethod
    def update_status(order_id, new_status, date_field, date_value):
        order = Order.query.get(order_id)
        
        if not order:
            return None
        
        order.status = new_status
        
        if date_field:
            setattr(order, date_field, date_value)
        
        db.session.commit()
        
        return order
    