"""
MVTec 数据集转换脚本：将 MVTec 格式转换为 YOLO 格式，并导入系统数据库
"""
import os
import json
import shutil
import pymysql
from PIL import Image
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, '训练数据')
YOLO_DIR = os.path.join(BASE_DIR, 'dataset_yolo')
DB = dict(host='localhost', port=3306, user='root', password='root',
          database='defect_detection', charset='utf8mb4',
          cursorclass=pymysql.cursors.DictCursor, autocommit=True)

# 三个产品类别及其缺陷类型
CATEGORIES = {
    'bottle':    ['broken_large', 'broken_small', 'contamination'],
    'metal_nut': ['bent', 'color', 'flip', 'scratch'],
    'screw':     ['manipulated_front', 'scratch_head', 'scratch_neck', 'thread_side', 'thread_top'],
}

# 构建全局类别 id 映射（good 不参与训练）
CLASS_NAMES = []
for cat, defects in CATEGORIES.items():
    for d in defects:
        label = f'{cat}_{d}'
        if label not in CLASS_NAMES:
            CLASS_NAMES.append(label)

def mask_to_bbox(mask_path):
    """将二值掩码图转换为 YOLO 归一化边界框 [x_center, y_center, w, h]"""
    mask = np.array(Image.open(mask_path).convert('L'))
    rows = np.any(mask > 128, axis=1)
    cols = np.any(mask > 128, axis=0)
    if not rows.any():
        return None
    y_min, y_max = np.where(rows)[0][[0, -1]]
    x_min, x_max = np.where(cols)[0][[0, -1]]
    h, w = mask.shape
    x_c = (x_min + x_max) / 2 / w
    y_c = (y_min + y_max) / 2 / h
    bw = (x_max - x_min) / w
    bh = (y_max - y_min) / h
    return x_c, y_c, bw, bh

def prepare_dataset():
    # 清理并重建输出目录
    if os.path.exists(YOLO_DIR):
        shutil.rmtree(YOLO_DIR)
    for split in ['train', 'val', 'test']:
        os.makedirs(os.path.join(YOLO_DIR, 'images', split), exist_ok=True)
        os.makedirs(os.path.join(YOLO_DIR, 'labels', split), exist_ok=True)

    train_imgs, val_imgs, test_imgs = [], [], []
    total = 0

    for cat, defects in CATEGORIES.items():
        cat_dir = os.path.join(DATA_DIR, cat)

        # ── 缺陷图片（有 ground_truth 掩码）→ 80% train + 20% val
        for defect in defects:
            class_id = CLASS_NAMES.index(f'{cat}_{defect}')
            img_dir   = os.path.join(cat_dir, 'test', defect)
            mask_dir  = os.path.join(cat_dir, 'ground_truth', defect)
            if not os.path.isdir(img_dir):
                continue
            imgs = sorted([f for f in os.listdir(img_dir) if f.lower().endswith(('.png','.jpg'))])
            split_idx = max(1, int(len(imgs) * 0.8))
            for i, fname in enumerate(imgs):
                split = 'train' if i < split_idx else 'val'
                src_img  = os.path.join(img_dir, fname)
                stem     = f'{cat}_{defect}_{os.path.splitext(fname)[0]}'
                dst_img  = os.path.join(YOLO_DIR, 'images', split, stem + '.png')
                shutil.copy2(src_img, dst_img)

                # 找对应掩码（文件名含 _mask）
                mask_name = os.path.splitext(fname)[0] + '_mask.png'
                mask_path = os.path.join(mask_dir, mask_name)
                label_path = os.path.join(YOLO_DIR, 'labels', split, stem + '.txt')
                if os.path.exists(mask_path):
                    bbox = mask_to_bbox(mask_path)
                    if bbox:
                        x_c, y_c, bw, bh = bbox
                        with open(label_path, 'w') as f:
                            f.write(f'{class_id} {x_c:.6f} {y_c:.6f} {bw:.6f} {bh:.6f}\n')
                    else:
                        open(label_path, 'w').close()
                else:
                    open(label_path, 'w').close()

                (train_imgs if split == 'train' else val_imgs).append(dst_img)
                total += 1

        # ── 测试集 good 图片也放入 test split（无标签，用于评估）
        good_test_dir = os.path.join(cat_dir, 'test', 'good')
        if os.path.isdir(good_test_dir):
            for fname in os.listdir(good_test_dir):
                if not fname.lower().endswith(('.png','.jpg')):
                    continue
                stem = f'{cat}_good_{os.path.splitext(fname)[0]}'
                dst  = os.path.join(YOLO_DIR, 'images', 'test', stem + '.png')
                shutil.copy2(os.path.join(good_test_dir, fname), dst)
                open(os.path.join(YOLO_DIR, 'labels', 'test', stem + '.txt'), 'w').close()
                test_imgs.append(dst)
                total += 1

    # 生成 data.yaml
    yaml_path = os.path.join(YOLO_DIR, 'data.yaml')
    yaml_content = f"""path: {YOLO_DIR.replace(chr(92), '/')}
train: images/train
val:   images/val
test:  images/test

nc: {len(CLASS_NAMES)}
names: {CLASS_NAMES}
"""
    with open(yaml_path, 'w', encoding='utf-8') as f:
        f.write(yaml_content)

    print(f'YOLO 数据集生成完成：')
    print(f'  训练集: {len(train_imgs)} 张')
    print(f'  验证集: {len(val_imgs)} 张')
    print(f'  测试集: {len(test_imgs)} 张')
    print(f'  类别数: {len(CLASS_NAMES)}')
    print(f'  data.yaml: {yaml_path}')
    print(f'  类别列表: {CLASS_NAMES}')
    return yaml_path, train_imgs, val_imgs, test_imgs

def import_to_db(yaml_path, train_imgs, val_imgs, test_imgs):
    conn = pymysql.connect(**DB)
    cur = conn.cursor()

    # 1. 插入原始图像记录（取前100张避免太多，软著展示用）
    all_imgs = train_imgs[:60] + val_imgs[:20] + test_imgs[:20]
    img_ids = []
    for p in all_imgs:
        fname = os.path.basename(p)
        # 判断类别
        parts = fname.split('_')
        src = parts[0] if parts else 'unknown'
        cur.execute("""
            INSERT INTO raw_images (filename, file_path, source_type, detect_status, remarks)
            VALUES (%s, %s, %s, 0, %s)
        """, (fname, p, 'production_line', f'MVTec dataset - {src}'))
        img_ids.append(cur.lastrowid)

    # 2. 插入数据集划分记录
    cur.execute("""
        INSERT INTO dataset_division
        (dataset_name, division_ratio, sample_count, status,
         train_path, val_path, test_path, operator)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        'MVTec工业缺陷数据集_YOLO',
        f'{len(train_imgs)}:{len(val_imgs)}:{len(test_imgs)}',
        len(train_imgs) + len(val_imgs) + len(test_imgs),
        'done',
        os.path.join(YOLO_DIR, 'images', 'train').replace('\\', '/'),
        os.path.join(YOLO_DIR, 'images', 'val').replace('\\', '/'),
        os.path.join(YOLO_DIR, 'images', 'test').replace('\\', '/'),
        'system'
    ))

    # 3. 插入缺陷标注样例（前20张训练图）
    for p in train_imgs[:20]:
        fname = os.path.basename(p)
        parts = fname.split('_')
        # 从文件名推断缺陷类型，格式 cat_defect_xxx.png
        if len(parts) >= 2:
            defect_type = '_'.join(parts[1:-1]) if len(parts) > 2 else parts[1]
            if img_ids:
                cur.execute("""
                    INSERT INTO defect_annotation (image_id, defect_type, operator, status)
                    VALUES (%s, %s, %s, %s)
                """, (img_ids[0], defect_type, 'system', 'active'))

    conn.close()
    print(f'\n数据库导入完成：')
    print(f'  原始图像记录: {len(img_ids)} 条')
    print(f'  数据集划分记录: 1 条')
    print(f'  缺陷标注样例: 20 条')

if __name__ == '__main__':
    print('=== MVTec 数据集准备中 ===\n')
    yaml_path, train_imgs, val_imgs, test_imgs = prepare_dataset()
    print('\n=== 导入数据库 ===\n')
    import_to_db(yaml_path, train_imgs, val_imgs, test_imgs)
    print('\n=== 完成 ===')
    print(f'data.yaml 路径（训练任务中使用）:')
    print(f'  {yaml_path}')
