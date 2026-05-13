from flask import Blueprint, request, jsonify
from models.training_monitoring import TrainingMonitoring, TrainingMonitoringDAO
from datetime import datetime

bp = Blueprint('training_monitoring', __name__)
dao = TrainingMonitoringDAO()

def row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    for k, v in d.items():
        if isinstance(v, datetime):
            d[k] = v.strftime('%Y-%m-%d %H:%M:%S')
    return d

@bp.route('/api/training_monitoring', methods=['GET'])
def list_all():
    task_name = request.args.get('task_name')
    if task_name:
        row = dao.get_by_task(task_name)
        return jsonify(row_to_dict(row) if row else {})
    return jsonify([row_to_dict(r) for r in dao.list_all()])

@bp.route('/api/training_monitoring', methods=['POST'])
def create():
    data = request.get_json()
    obj = TrainingMonitoring(**{k: v for k, v in data.items() if hasattr(TrainingMonitoring(), k)})
    new_id = dao.create(obj)
    return jsonify({'id': new_id, 'message': '创建成功'}), 201

@bp.route('/api/training_monitoring/<int:id>', methods=['GET'])
def get_one(id):
    row = dao.get_by_id(id)
    if not row:
        return jsonify({'message': '记录不存在'}), 404
    return jsonify(row_to_dict(row))

@bp.route('/api/training_monitoring/<int:id>', methods=['PUT'])
def update(id):
    data = request.get_json()
    dao.update(id, data)
    return jsonify({'message': '更新成功'})

@bp.route('/api/training_monitoring/<int:id>', methods=['DELETE'])
def delete(id):
    dao.delete(id)
    return jsonify({'message': '删除成功'})
