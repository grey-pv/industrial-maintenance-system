# routes/failure_routes.py
from flask import Blueprint, jsonify, request
from services import FailureService

bp = Blueprint('failure', __name__)

@bp.route('/failures', methods=['POST'])
def create_failure():
    data = request.get_json()
    try:
        failure = FailureService.create(data)
        return jsonify({"id": str(failure.id), "description": failure.description}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        return jsonify({"error": "Internal server error"}), 500

@bp.route('/failures', methods=['GET'])
def list_failures():
    try:
        failures = FailureService.get_all()
        response = [{"id": str(f.id), "description": f.description, "equipment_id": str(f.equipment_id)} for f in failures]
        return jsonify(response), 200
    except Exception:
        return jsonify({"error": "Internal server error"}), 500

@bp.route('/equipment/<id>/failures', methods=['GET'])
def get_failures_by_equipment(id):
    try:
        failures = FailureService.get_by_equipment(id)
        response = [{"id": str(f.id), "description": f.description, "criticality": f.criticality.value} for f in failures]
        return jsonify(response), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        return jsonify({"error": "Internal server error"}), 500