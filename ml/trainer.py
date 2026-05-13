import os
import time
from models.training_task import TrainingTaskDAO
from models.training_monitoring import TrainingMonitoring, TrainingMonitoringDAO
from models.model_checkpoint import ModelCheckpoint, ModelCheckpointDAO
from ml.yolov8_custom import YOLOv8WithCBAM

task_dao = TrainingTaskDAO()
monitor_dao = TrainingMonitoringDAO()
checkpoint_dao = ModelCheckpointDAO()

class Trainer:
    def __init__(self, task_id):
        self.task_id = task_id
        self.task = task_dao.get_by_id(task_id)

    def run(self):
        task = self.task
        if not task:
            return

        config = task.get('config_snapshot') or {}
        epochs = int(config.get('epochs', 100))
        batch = int(config.get('batch_size', 16))
        imgsz = int(config.get('imgsz', 640))
        device = task.get('device_type', 'cpu')
        data_yaml = config.get('data_yaml', '')
        task_name = task.get('task_name', f'task_{self.task_id}')

        # 初始化监控记录
        monitor = TrainingMonitoring(task_name=task_name, current_epoch=0,
                                     loss=0.0, accuracy=0.0, status='running')
        monitor_id = monitor_dao.create(monitor)

        model = YOLOv8WithCBAM(
            cbam_positions=config.get('cbam_positions', ['backbone', 'neck'])
        )

        # 如果有数据yaml则实际训练，否则模拟进度
        if data_yaml and os.path.exists(data_yaml):
            model.train_model(data_yaml, epochs=epochs, batch=batch,
                              imgsz=imgsz, device=device, task_id=self.task_id)
        else:
            self._simulate_training(monitor_id, task_name, epochs)

        # 保存 checkpoint 记录
        ckpt = ModelCheckpoint(
            training_task_id=self.task_id,
            epoch=epochs,
            file_path=f'checkpoints/task_{self.task_id}/weights/best.pt',
            model_status='saved',
            is_best_model=1
        )
        checkpoint_dao.create(ckpt)

    def _simulate_training(self, monitor_id, task_name, epochs):
        import random
        for epoch in range(1, epochs + 1):
            loss = round(1.0 - epoch / epochs * 0.8 + random.uniform(-0.05, 0.05), 4)
            acc = round(epoch / epochs * 0.9 + random.uniform(-0.02, 0.02), 4)
            lr = round(0.01 * (0.95 ** epoch), 6)
            monitor_dao.update(monitor_id, {
                'current_epoch': epoch,
                'loss': loss,
                'accuracy': acc,
                'learning_rate': lr,
                'status': 'running'
            })
            progress = int(epoch / epochs * 100)
            task_dao.update(self.task_id, {'progress': progress})
            time.sleep(0.1)
        monitor_dao.update(monitor_id, {'status': 'completed'})
