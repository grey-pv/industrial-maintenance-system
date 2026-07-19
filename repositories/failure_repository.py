from models import Failure
from extensions import db


class FailureRepository:
    
    @staticmethod
    def get_all():
        return Failure.query.all()
    
    @staticmethod
    def get_by_id(failure_id):
        return Failure.query.get(failure_id)
    
    @staticmethod
    def get_by_equipment(equipment_id):
        return Failure.query.filter_by(equipment_id=equipment_id).all()
    
    @staticmethod
    def create(data):
        failure = Failure(**data)
        try:
            db.session.add(failure)
            db.session.commit()
            return failure
        except Exception:
            db.session.rollback()
            raise