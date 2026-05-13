from flask import Blueprint, request, jsonify
from models.training_task import TrainingTask, TrainingTaskDAO
from datetime import datetime
import threading

bp = Blueprint('training_tasks', __name__)
dao = TrainingTaskDAO()

def row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    for k, v in d.items():
        if isinstance(v, datetime):
            d[k] = v.strftime('%Y-%m-%d %H:%M:%S')
    return d

@bp.route('/api/training_tasks', methods=['GET'])
def list_all():
    return jsonify([row_to_dict(r) for r in dao.list_all()])

@bp.route('/api/training_tasks', methods=['POST'])
def create():
    data = request.get_json()
    obj = TrainingTask(**{k: v for k, v in data.items() if hasattr(TrainingTask(), k)})
    new_id = dao.create(obj)

    # 异步启动训练任务
    def run_training(task_id):
        from ml.trainer import Trainer
        dao.update(task_id, {'status': 'running', 'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')})
        try:
            trainer = Trainer(task_id)
            trainer.run()
            dao.update(task_id, {'status': 'completed', 'progress': 100,
                                  'end_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')})
        except Exception as e:
            dao.update(task_id, {'status': 'failed', 'end_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')})

    t = threading.Thread(target=run_training, args=(new_id,), daemon=True)
    t.start()
    return jsonify({'id': new_id, 'message': '训练任务已启动'}), 201

@bp.route('/api/training_tasks/<int:id>', methods=['GET'])
def get_one(id):
    row = dao.get_by_id(id)
    if not row:
        return jsonify({'message': '记录不存在'}), 404
    return jsonify(row_to_dict(row))

@bp.route('/api/training_tasks/<int:id>', methods=['PUT'])
def update(id):
    data = request.get_json()
    dao.update(id, data)
    return jsonify({'message': '更新成功'})

@bp.route('/api/training_tasks/<int:id>', methods=['DELETE'])
def delete(id):
    dao.delete(id)
    return jsonify({'message': '删除成功'})
