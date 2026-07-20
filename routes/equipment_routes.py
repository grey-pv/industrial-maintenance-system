from flask import Blueprint, jsonify, request
from services import EquipmentService

bp = Blueprint('equipment', __name__)

@bp.route('/equipment', methods=['POST'])
def create_equipment():
    data = request.get_json()
    try:
        equipment = EquipmentService.create(data)
        return jsonify({"id": str(equipment.id), "name": equipment.name}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception as e:
        print(f"ERRO: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Internal server error"}), 500



@bp.route('/equipment', methods=['GET'])
def list_equipment():
    try:
        equipments = EquipmentService.get_all()
        response = [{"id": str(eq.id), "name": eq.name} for eq in equipments]
        return jsonify(response), 200
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@bp.route('/equipment/<id>', methods=['GET'])
def get_equipment(id):
    try:
        equipment = EquipmentService.get_by_id(id)
        if not equipment:
            return jsonify({"error": "Equipamento não encontrado"}), 404
            
        return jsonify({"id": str(equipment.id), "name": equipment.name}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@bp.route('/equipment/<id>', methods=['PATCH'])
def update_equipment(id):
    data = request.get_json()
    try:
        equipment = EquipmentService.update(id, data)
        if not equipment:
            return jsonify({"error": "Equipamento não encontrado"}), 404
            
        return jsonify({"id": str(equipment.id), "name": equipment.name}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        return jsonify({"error": "Internal server error"}), 500