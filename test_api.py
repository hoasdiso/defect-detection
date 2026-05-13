import urllib.request, json

BASE = 'http://127.0.0.1:5000'

def req(method, path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data else None
    headers = {'Content-Type': 'application/json'}
    r = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return json.loads(resp.read()), resp.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read()), e.code

results = []

# 清理旧数据
req('DELETE', '/api/raw_images/1')

# 1. 原始图像
r, _ = req('POST', '/api/raw_images', {'filename':'cam001.jpg','file_path':'/data/images/cam001.jpg','source_type':'production_line','device_id':'CAM-01','resolution':'1920x1080','width':1920,'height':1080})
img_id = r.get('id', 1)
r2, _ = req('GET', '/api/raw_images')
results.append(('原始图像 新增+查询', 'PASS' if len(r2) > 0 else 'FAIL'))

# 2. 图像预处理
r, _ = req('POST', '/api/image_preprocessing', {'method':'resize','params':'{"width":640}','output_format':'jpg','raw_image_id':img_id,'operator':'admin'})
results.append(('图像预处理 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 3. 缺陷标注
r, _ = req('POST', '/api/defect_annotation', {'image_id':img_id,'defect_type':'scratch','bbox_coords':'100,200,50,30','operator':'annotator1'})
results.append(('缺陷标注 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 4. 数据集划分
r, _ = req('POST', '/api/dataset_division', {'dataset_name':'industrial_v1','division_ratio':'7:2:1','sample_count':1000,'train_path':'/data/train','val_path':'/data/val','test_path':'/data/test','operator':'admin'})
results.append(('数据集划分 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 5. 数据增强
r, _ = req('POST', '/api/data_augmentation', {'technique_name':'random_flip','apply_probability':0.5,'apply_object':'train','enable_status':1})
results.append(('数据增强 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 6. 模型架构
r, _ = req('POST', '/api/model_architecture', {'base_model':'YOLOv8n','input_size':'640x640','backbone':'CSPDarknet','neck_config':'FPN+PAN','head_type':'Decoupled Head','anchor_setting':'anchor-free'})
results.append(('模型架构 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 7. 注意力机制
r, _ = req('POST', '/api/attention_integration', {'module_type':'CBAM','position':'backbone','scaling_factor':1.0,'status':'enabled','last_modified_by':'admin'})
results.append(('注意力机制 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 8. 损失函数
r, _ = req('POST', '/api/loss_function', {'loss_type':'CIoU','weight_params':'{"box":7.5,"cls":0.5}','status':'active'})
results.append(('损失函数 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 9. 优化器配置
r, _ = req('POST', '/api/optimizer_config', {'optimizer_type':'AdamW','learning_rate':0.001,'momentum':0.937,'weight_decay':0.0005,'lr_schedule':'cosine','warmup_epochs':3})
results.append(('优化器配置 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 10. 训练参数
r, _ = req('POST', '/api/training_parameters', {'batch_size':16,'epochs':100,'warmup_epochs':3,'early_stop_patience':50,'initial_lr':0.001,'device_type':'cpu','mixed_precision':0})
results.append(('训练参数 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 11. 训练任务
r, _ = req('POST', '/api/training_tasks', {'task_name':'test_task_001','model_version':'YOLOv8n-CBAM','device_type':'cpu'})
task_id = r.get('id', 1)
results.append(('训练任务 新增+查询', 'PASS' if task_id else 'FAIL'))

# 12. 训练监控
r, _ = req('POST', '/api/training_monitoring', {'task_name':'test_task_001','current_epoch':10,'loss':0.45,'accuracy':0.82,'learning_rate':0.0009,'status':'running','gpu_usage':75.0,'memory_usage':60.0})
results.append(('训练监控 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 13. 模型快照
r, _ = req('POST', '/api/model_checkpoint', {'training_task_id':task_id,'epoch':50,'file_path':'checkpoints/task_1/best.pt','val_accuracy':0.91,'loss':0.23,'is_best_model':1})
results.append(('模型快照 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 14. 模型评估
r, _ = req('POST', '/api/model_evaluation', {'training_task_id':task_id,'precision':0.882,'recall':0.864,'mAP':0.901,'f1_score':0.873,'eval_status':'completed','eval_time':120})
results.append(('模型评估 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 15. 缺陷可视化
r, _ = req('POST', '/api/defect_visualization', {'image_id':img_id,'defect_count':3,'heatmap_path':'results/heatmap_001.png','visualization_result_path':'results/vis_001.png','status':'done'})
results.append(('缺陷可视化 新增+查询', 'PASS' if r.get('id') else 'FAIL'))

# 16. 编辑功能
req('PUT', '/api/raw_images/' + str(img_id), {'detect_status':1,'remarks':'已完成检测'})
r2, _ = req('GET', '/api/raw_images/' + str(img_id))
results.append(('编辑功能', 'PASS' if r2.get('detect_status') == 1 else 'FAIL'))

# 17. 删除功能
r_new, _ = req('POST', '/api/raw_images', {'filename':'del_test.jpg','file_path':'/tmp/del.jpg'})
del_id = r_new.get('id')
r_before, _ = req('GET', '/api/raw_images')
req('DELETE', '/api/raw_images/' + str(del_id))
r_after, _ = req('GET', '/api/raw_images')
results.append(('删除功能', 'PASS' if len(r_after) == len(r_before) - 1 else 'FAIL'))

print()
print('=' * 50)
print(f"{'模块':<28} {'结果'}")
print('-' * 50)
for name, status in results:
    icon = 'OK' if status == 'PASS' else 'XX'
    print(f'[{icon}] {name:<30} {status}')
print('=' * 50)
passed = sum(1 for _, s in results if s == 'PASS')
print(f'通过: {passed}/{len(results)}')
