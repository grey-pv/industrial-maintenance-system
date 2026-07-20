from flask import Blueprint, jsonify, request
from services import OrderService
from datetime import datetime

bp = Blueprint('order', __name__)

@bp.route('/orders', methods=['POST'])
def open_order():
    data = request.get_json()
    try:
        order = OrderService.open_order(data)
        return jsonify({"id": str(order.id), "status": order.status.value, "opened_at": order.opened_at.isoformat()}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception as e:
        print(f"ERRO: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Internal server error"}), 500

@bp.route('/orders', methods=['GET'])
def list_orders():
    try:
        orders = OrderService.get_all()
        response = [{"id": str(o.id), "status": o.status.value, "equipment_id": str(o.equipment_id)} for o in orders]
        return jsonify(response), 200
    except Exception:
        return jsonify({"error": "Internal server error"}), 500

@bp.route('/orders/<id>/start', methods=['PATCH'])
def start_order(id):
    try:
        order = OrderService.start_order(id)
        return jsonify({"id": str(order.id), "status": order.status.value, "started_at": order.started_at.isoformat()}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        return jsonify({"error": "Internal server error"}), 500

@bp.route('/orders/<id>/close', methods=['PATCH'])
def close_order(id):
    data = request.get_json()
    try:
        order = OrderService.close_order(id, data.get('notes', ''))
        return jsonify({"id": str(order.id), "status": order.status.value, "closed_at": order.closed_at.isoformat()}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        return jsonify({"error": "Internal server error"}), 500