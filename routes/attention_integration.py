from flask import Blueprint, request, jsonify
from models.attention_integration import AttentionIntegration, AttentionIntegrationDAO
from datetime import datetime

bp = Blueprint('attention_integration', __name__)
dao = AttentionIntegrationDAO()

def row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    for k, v in d.items():
        if isinstance(v, datetime):
            d[k] = v.strftime('%Y-%m-%d %H:%M:%S')
    return d

@bp.route('/api/attention_integration', methods=['GET'])
def list_all():
    return jsonify([row_to_dict(r) for r in dao.get_all()])

@bp.route('/api/attention_integration', methods=['POST'])
def create():
    data = request.get_json()
    obj = AttentionIntegration(**{k: v for k, v in data.items() if hasattr(AttentionIntegration(), k)})
    new_id = dao.create(obj)
    return jsonify({'id': new_id, 'message': '创建成功'}), 201

@bp.route('/api/attention_integration/<int:id>', methods=['GET'])
def get_one(id):
    row = dao.get_by_id(id)
    if not row:
        return jsonify({'message': '记录不存在'}), 404
    return jsonify(row_to_dict(row))

@bp.route('/api/attention_integration/<int:id>', methods=['PUT'])
def update(id):
    data = request.get_json()
    dao.update(id, data)
    return jsonify({'message': '更新成功'})

@bp.route('/api/attention_integration/<int:id>', methods=['DELETE'])
def delete(id):
    dao.delete(id)
    return jsonify({'message': '删除成功'})
