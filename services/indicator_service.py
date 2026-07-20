from repositories import FailureRepository, OrderRepository
from models import MaintenanceStatus
import pandas as pd


class IndicatorService:

    @staticmethod
    def calculate_mtbf(equipment_id):
        failures = FailureRepository.get_by_equipment(equipment_id)

        if len(failures) < 2:
            return None

        df = pd.DataFrame([{"occurred_at": f.occurred_at} for f in failures])
        df = df.sort_values("occurred_at")
        df["interval"] = df["occurred_at"].diff()
        df["interval_hours"] = df["interval"].dt.total_seconds() / 3600
        return round(df["interval_hours"].dropna().mean(), 2)

    @staticmethod
    def calculate_mttr(equipment_id):
        orders = OrderRepository.get_by_equipment(equipment_id)
        closed = [o for o in orders if o.status == MaintenanceStatus.CLOSED]

        if not closed:
            return None

        df = pd.DataFrame([{"started_at": o.started_at, "closed_at": o.closed_at} for o in closed])
        df["duration"] = df["closed_at"] - df["started_at"]
        df["duration_hours"] = df["duration"].dt.total_seconds() / 3600
        return round(df["duration_hours"].mean(), 2)