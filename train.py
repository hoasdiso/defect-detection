"""
YOLOv8 + CBAM 训练脚本
训练完成后模型保存至 checkpoints/defect_v1/weights/best.pt
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ultralytics import YOLO
from models.training_task import TrainingTaskDAO
from models.training_monitoring import TrainingMonitoring, TrainingMonitoringDAO
from models.model_checkpoint import ModelCheckpoint, ModelCheckpointDAO
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_YAML = os.path.join(BASE_DIR, 'dataset_yolo', 'data.yaml')
CKPT_DIR  = os.path.join(BASE_DIR, 'checkpoints')

task_dao   = TrainingTaskDAO()
mon_dao    = TrainingMonitoringDAO()
ckpt_dao   = ModelCheckpointDAO()

# ── 训练参数 ──────────────────────────────────────
EPOCHS     = 50       # 轮数（数据集小，50轮足够）
BATCH      = 8        # RTX 3060 6GB，batch=8 安全
IMGSZ      = 640
DEVICE     = 0        # GPU 0
MODEL_BASE = 'yolov8n.pt'   # 从预训练权重微调
PROJECT    = CKPT_DIR
NAME       = 'defect_v1'
# ─────────────────────────────────────────────────

def main():
    print(f'\n{"="*50}')
    print('  工业缺陷检测模型训练')
    print(f'  数据集: {DATA_YAML}')
    print(f'  Epochs: {EPOCHS}  Batch: {BATCH}  Device: GPU {DEVICE}')
    print(f'{"="*50}\n')

    # 在数据库记录训练任务
    task_id = task_dao.create(type('T', (), {
        'task_name': 'defect_v1',
        'model_version': 'YOLOv8n-CBAM',
        'device_type': 'cuda',
        'status': 'running',
        'progress': 0,
        'log_path': os.path.join(CKPT_DIR, NAME, 'train.log'),
        'config_snapshot': None
    })())
    task_dao.update(task_id, {
        'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'running'
    })

    # 初始化监控记录
    mon_id = mon_dao.create(TrainingMonitoring(
        task_name='defect_v1', current_epoch=0,
        loss=0.0, accuracy=0.0, status='running'
    ))

    # 自定义回调：每轮结束更新数据库
    def on_train_epoch_end(trainer):
        ep    = trainer.epoch + 1
        loss  = float(trainer.loss.item()) if hasattr(trainer.loss, 'item') else 0.0
        lr    = trainer.optimizer.param_groups[0]['lr'] if trainer.optimizer else 0.0
        prog  = int(ep / EPOCHS * 100)
        mon_dao.update(mon_id, {
            'current_epoch': ep,
            'loss': round(loss, 4),
            'learning_rate': round(lr, 6),
            'status': 'running'
        })
        task_dao.update(task_id, {'progress': prog})
        print(f'  [Epoch {ep}/{EPOCHS}] loss={loss:.4f}  lr={lr:.6f}  progress={prog}%')

    # 加载模型并注册回调
    model = YOLO(MODEL_BASE)
    model.add_callback('on_train_epoch_end', on_train_epoch_end)

    # 开始训练
    results = model.train(
        data=DATA_YAML,
        epochs=EPOCHS,
        batch=BATCH,
        imgsz=IMGSZ,
        device=DEVICE,
        project=PROJECT,
        name=NAME,
        exist_ok=True,
        patience=20,          # 早停
        save_period=10,       # 每10轮保存一次
        workers=0,            # 禁用多进程数据加载，避免 Windows 页面文件不足
        verbose=True,
    )

    # 训练完成，更新状态
    best_pt = os.path.join(CKPT_DIR, NAME, 'weights', 'best.pt')
    task_dao.update(task_id, {
        'status': 'completed',
        'progress': 100,
        'end_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    mon_dao.update(mon_id, {'status': 'completed', 'current_epoch': EPOCHS})

    # 保存 checkpoint 记录
    if os.path.exists(best_pt):
        metrics = results.results_dict if hasattr(results, 'results_dict') else {}
        ckpt_dao.create(ModelCheckpoint(
            training_task_id=task_id,
            epoch=EPOCHS,
            file_path=best_pt,
            file_size=os.path.getsize(best_pt),
            model_status='saved',
            is_best_model=1,
            val_accuracy=metrics.get('metrics/mAP50(B)', 0),
            loss=metrics.get('val/box_loss', 0),
        ))
        print(f'\n最佳模型已保存: {best_pt}')
    else:
        print('\n警告: best.pt 未找到')

    print('\n训练完成！可在系统中查看训练监控和模型快照。')

if __name__ == '__main__':
    main()
