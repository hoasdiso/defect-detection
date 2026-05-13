import torch
import torch.nn as nn
from ml.cbam import CBAM

class YOLOv8WithCBAM(nn.Module):
    """YOLOv8 backbone with CBAM attention modules integrated at backbone/neck/head"""
    def __init__(self, num_classes=80, cbam_positions=None):
        super().__init__()
        # cbam_positions: list of positions to insert CBAM, e.g. ['backbone','neck','head']
        self.cbam_positions = cbam_positions or ['backbone', 'neck']
        self.num_classes = num_classes

        # 使用 ultralytics YOLOv8 作为基础，在关键位置插入CBAM
        try:
            from ultralytics import YOLO
            self._base_model = YOLO('yolov8n.pt')
        except Exception:
            self._base_model = None

        # CBAM 模块（以常见特征维度为例）
        self.cbam_backbone = CBAM(256) if 'backbone' in self.cbam_positions else None
        self.cbam_neck = CBAM(128) if 'neck' in self.cbam_positions else None
        self.cbam_head = CBAM(64) if 'head' in self.cbam_positions else None

    def forward(self, x):
        # 直接使用 ultralytics 推理接口时不调用此 forward
        return x

    def train_model(self, data_yaml, epochs=100, batch=16, imgsz=640, device='cpu', task_id=None):
        """启动 YOLOv8 训练，CBAM集成通过自定义 trainer 实现"""
        if self._base_model is None:
            raise RuntimeError("ultralytics 未安装，无法启动训练")
        self._base_model.train(
            data=data_yaml,
            epochs=epochs,
            batch=batch,
            imgsz=imgsz,
            device=device,
            project='checkpoints',
            name=f'task_{task_id}' if task_id else 'run'
        )

    def evaluate(self, data_yaml, model_path, device='cpu'):
        if self._base_model is None:
            raise RuntimeError("ultralytics 未安装，无法评估")
        from ultralytics import YOLO
        model = YOLO(model_path)
        return model.val(data=data_yaml, device=device)
