from flask import Blueprint, request, jsonify
from models.defect_annotation import DefectAnnotation, DefectAnnotationDAO
from datetime import datetime

bp = Blueprint('defect_annotation', __name__)
dao = DefectAnnotationDAO()

def row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    for k, v in d.items():
        if isinstance(v, datetime):
            d[k] = v.strftime('%Y-%m-%d %H:%M:%S')
    return d

@bp.route('/api/defect_annotation', methods=['GET'])
def list_all():
    image_id = request.args.get('image_id')
    if image_id:
        rows = dao.list_by_image(int(image_id))
    else:
        rows = dao.get_all()
    return jsonify([row_to_dict(r) for r in rows])

@bp.route('/api/defect_annotation', methods=['POST'])
def create():
    data = request.get_json()
    obj = DefectAnnotation(**{k: v for k, v in data.items() if hasattr(DefectAnnotation(), k)})
    new_id = dao.create(obj)
    return jsonify({'id': new_id, 'message': '创建成功'}), 201

@bp.route('/api/defect_annotation/<int:id>', methods=['GET'])
def get_one(id):
    row = dao.get_by_id(id)
    if not row:
        return jsonify({'message': '记录不存在'}), 404
    return jsonify(row_to_dict(row))

@bp.route('/api/defect_annotation/<int:id>', methods=['PUT'])
def update(id):
    data = request.get_json()
    dao.update(id, data)
    return jsonify({'message': '更新成功'})

@bp.route('/api/defect_annotation/<int:id>', methods=['DELETE'])
def delete(id):
    dao.delete(id)
    return jsonify({'message': '删除成功'})
