# 基于工业质量缺陷检测与分析的深度学习算法研究系统

使用 YOLOv8/YOLOv26 + CBAM 注意力机制等深度学习算法进行工业缺陷检测。

---

## 功能特性

- **目标检测**：基于 YOLOv8 / YOLOv26 的缺陷目标检测
- **注意力机制**：集成 CBAM 注意力模块提升检测精度
- **数据增强**：支持多种图像数据增强策略
- **数据集管理**：自动数据集划分（训练/验证/测试）
- **训练评估**：完整的训练流程与评估指标
- **Web 可视化**：基于 Flask 的检测结果展示页面

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 深度学习框架 | PyTorch |
| 目标检测 | YOLOv8 / YOLOv26 |
| 注意力机制 | CBAM (Convolutional Block Attention Module) |
| 数据增强 | Albumentations |
| Web 框架 | Flask |
| 数据库 | MySQL |

---

## 快速开始

### 环境要求

- Python 3.8+
- PyTorch 2.0+
- MySQL 8.0

### 安装

```bash
pip install -r requirements.txt
```

### 训练模型

```bash
python train.py
```

### 启动 Web 服务

```bash
python app.py
```

访问 **http://localhost:5000**

---

## 项目结构

```
├── app.py                        # Flask 应用入口
├── train.py                      # 训练脚本
├── prepare_dataset.py            # 数据集准备与划分
├── config.py                     # 配置文件
├── test_api.py                   # API 测试
├── ml/
│   ├── trainer.py                # 训练器
│   ├── evaluator.py              # 评估器
│   ├── yolov8_custom.py          # YOLO 自定义模型
│   └── cbam.py                   # CBAM 注意力模块
├── models/
│   ├── image_preprocessing.py    # 图像预处理
│   ├── data_augmentation.py      # 数据增强
│   ├── dataset_division.py       # 数据集划分
│   ├── defect_annotation.py      # 缺陷标注
│   ├── defect_visualization.py   # 结果可视化
│   ├── loss_function_config.py   # 损失函数配置
│   ├── attention_integration.py  # 注意力集成
│   └── db.py                     # 数据库操作
├── routes/                       # Flask 路由
├── templates/                    # 页面模板
├── static/                       # 静态资源
└── dataset_yolo/                 # 数据集
```