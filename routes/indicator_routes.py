from flask import Blueprint, jsonify
from services.indicator_service import IndicatorService

bp = Blueprint('indicators', __name__)

@bp.route('/equipment/<id>/indicators', methods=['GET'])
def get_indicators(id):
    try:
        mtbf = IndicatorService.calculate_mtbf(id)
        mttr = IndicatorService.calculate_mttr(id)
        return jsonify({
            "equipment_id": id,
            "mtbf_hours": mtbf,
            "mttr_hours": mttr
        }), 200
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500