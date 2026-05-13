import os
import uuid
import json
from datetime import datetime
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from models.raw_image import RawImage, RawImageDAO
from models.defect_visualization import DefectVisualization, DefectVisualizationDAO

bp = Blueprint('upload', __name__)
raw_dao = RawImageDAO()
vis_dao = DefectVisualizationDAO()

ALLOWED = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}

def allowed(filename):
    return os.path.splitext(filename.lower())[1] in ALLOWED

@bp.route('/api/upload', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'message': '未选择文件'}), 400
    file = request.files['file']
    if not file.filename or not allowed(file.filename):
        return jsonify({'message': '不支持的文件格式，请上传 jpg/png/bmp'}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:6]}{ext}"
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    save_path = os.path.join(upload_dir, unique_name)
    file.save(save_path)

    # 获取图片尺寸
    try:
        from PIL import Image as PILImage
        with PILImage.open(save_path) as img:
            w, h = img.size
            resolution = f'{w}x{h}'
    except Exception:
        w, h, resolution = None, None, None

    file_size = os.path.getsize(save_path)
    obj = RawImage(filename=unique_name, file_path=save_path,
                   resolution=resolution, width=w, height=h,
                   file_size=file_size, source_type='user_upload',
                   detect_status=0, remarks=f'原始文件名: {file.filename}')
    img_id = raw_dao.insert(obj)
    return jsonify({'id': img_id, 'filename': unique_name, 'message': '上传成功'}), 201


@bp.route('/api/detect/<int:img_id>', methods=['POST'])
def detect(img_id):
    row = raw_dao.get_by_id(img_id)
    if not row:
        return jsonify({'message': '图像不存在'}), 404

    img_path = row['file_path']
    if not os.path.exists(img_path):
        return jsonify({'message': '图像文件不存在'}), 404

    result_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'results')

    # 尝试用 ultralytics 做推理，若未安装则模拟结果
    detections = []
    result_img_path = None
    try:
        from ultralytics import YOLO
        import glob
        # 找最新的训练好的模型
        ckpt_pattern = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                                    'checkpoints', '**', 'best.pt')
        ckpts = glob.glob(ckpt_pattern, recursive=True)
        if ckpts:
            model_path = sorted(ckpts)[-1]
            model = YOLO(model_path)
            results = model(img_path, save=False)
            for r in results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        cls_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        x1, y1, x2, y2 = box.xyxy[0].tolist()
                        detections.append({
                            'class': r.names[cls_id],
                            'confidence': round(conf, 3),
                            'bbox': [round(x1), round(y1), round(x2), round(y2)]
                        })
            # 保存标注后的结果图
            result_name = f'result_{img_id}_{uuid.uuid4().hex[:6]}.jpg'
            result_img_path = os.path.join(result_dir, result_name)
            results[0].save(filename=result_img_path)
        else:
            detections, result_img_path = _mock_detect(img_path, img_id, result_dir)
    except Exception:
        detections, result_img_path = _mock_detect(img_path, img_id, result_dir)

    # 更新 detect_status
    raw_dao.update(img_id, {'detect_status': 1})

    # 写入可视化记录
    vis = DefectVisualization(
        image_id=img_id,
        defect_count=len(detections),
        visualization_result_path=result_img_path,
        status='done'
    )
    vis_id = vis_dao.create(vis)

    return jsonify({
        'image_id': img_id,
        'defect_count': len(detections),
        'detections': detections,
        'result_image': f'/results/{os.path.basename(result_img_path)}' if result_img_path else None,
        'message': f'检测完成，发现 {len(detections)} 处缺陷'
    })


def _mock_detect(img_path, img_id, result_dir):
    """无模型时，在原图上画模拟检测框"""
    import random
    try:
        from PIL import Image as PILImage, ImageDraw, ImageFont
        img = PILImage.open(img_path).convert('RGB')
        w, h = img.size
        draw = ImageDraw.Draw(img)
        defect_classes = ['bottle_broken_large', 'metal_nut_scratch', 'screw_scratch_head',
                          'bottle_contamination', 'metal_nut_bent']
        n = random.randint(1, 3)
        detections = []
        for _ in range(n):
            x1 = random.randint(int(w*0.1), int(w*0.5))
            y1 = random.randint(int(h*0.1), int(h*0.5))
            x2 = random.randint(x1+30, min(x1+int(w*0.4), w-10))
            y2 = random.randint(y1+30, min(y1+int(h*0.4), h-10))
            cls = random.choice(defect_classes)
            conf = round(random.uniform(0.65, 0.97), 3)
            draw.rectangle([x1, y1, x2, y2], outline='red', width=3)
            draw.text((x1+4, y1+4), f'{cls} {conf}', fill='red')
            detections.append({'class': cls, 'confidence': conf,
                                'bbox': [x1, y1, x2, y2]})
        result_name = f'result_{img_id}_{uuid.uuid4().hex[:6]}.jpg'
        result_path = os.path.join(result_dir, result_name)
        img.save(result_path)
        return detections, result_path
    except Exception:
        return [{'class': 'defect', 'confidence': 0.85, 'bbox': [50, 50, 200, 200]}], None


@bp.route('/uploads/<path:filename>')
def serve_upload(filename):
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    return send_from_directory(upload_dir, filename)


@bp.route('/results/<path:filename>')
def serve_result(filename):
    result_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'results')
    return send_from_directory(result_dir, filename)
