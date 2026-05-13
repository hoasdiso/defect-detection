CREATE DATABASE IF NOT EXISTS defect_detection DEFAULT CHARACTER SET utf8mb4;
USE defect_detection;

CREATE TABLE IF NOT EXISTS raw_images (
    id INT AUTO_INCREMENT PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    resolution VARCHAR(50),
    width INT,
    height INT,
    file_size BIGINT,
    source_type VARCHAR(50) COMMENT '来源类型：production_line/laboratory/customer_feedback',
    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    device_id VARCHAR(100),
    line_id VARCHAR(100),
    detect_status TINYINT DEFAULT 0 COMMENT '0:未检测 1:已检测',
    remarks TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS image_preprocessing (
    id INT AUTO_INCREMENT PRIMARY KEY,
    method VARCHAR(100) NOT NULL COMMENT '预处理方法',
    params JSON COMMENT '方法参数',
    output_format VARCHAR(20) DEFAULT 'jpg',
    raw_image_id INT,
    status VARCHAR(20) DEFAULT 'pending' COMMENT 'pending/running/done/failed',
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    output_path VARCHAR(500),
    operator VARCHAR(100),
    FOREIGN KEY (raw_image_id) REFERENCES raw_images(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS defect_annotation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    image_id INT,
    defect_type VARCHAR(100) NOT NULL,
    bbox_coords VARCHAR(200) COMMENT 'x,y,w,h',
    operator VARCHAR(100),
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',
    FOREIGN KEY (image_id) REFERENCES raw_images(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS dataset_division (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dataset_name VARCHAR(200) NOT NULL,
    division_ratio VARCHAR(50) COMMENT '如 7:2:1',
    sample_count INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    division_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    train_path VARCHAR(500),
    val_path VARCHAR(500),
    test_path VARCHAR(500),
    operator VARCHAR(100),
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS data_augmentation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    technique_name VARCHAR(100) NOT NULL COMMENT '增强技术名称',
    apply_probability FLOAT DEFAULT 0.5 COMMENT '应用概率 0-1',
    apply_object VARCHAR(100) COMMENT '应用对象',
    params JSON COMMENT '增强参数',
    enable_status TINYINT DEFAULT 1 COMMENT '0:禁用 1:启用',
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS model_architecture (
    id INT AUTO_INCREMENT PRIMARY KEY,
    base_model VARCHAR(100) NOT NULL COMMENT '基础模型如YOLOv8n/s/m/l/x',
    input_size VARCHAR(20) DEFAULT '640x640',
    backbone VARCHAR(200),
    neck_config VARCHAR(200),
    head_type VARCHAR(100),
    anchor_setting VARCHAR(200),
    status VARCHAR(20) DEFAULT 'active',
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS attention_integration (
    id INT AUTO_INCREMENT PRIMARY KEY,
    module_type VARCHAR(100) NOT NULL COMMENT '注意力模块类型，如CBAM',
    position VARCHAR(100) COMMENT 'backbone/neck/detection_head',
    scaling_factor FLOAT DEFAULT 1.0 COMMENT '缩放因子 0-1',
    status VARCHAR(20) DEFAULT 'enabled',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_modified_by VARCHAR(100),
    comment TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS loss_function_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    loss_type VARCHAR(100) NOT NULL COMMENT '损失函数类型',
    weight_params JSON COMMENT '权重参数',
    optimizer_id INT,
    advanced_config JSON,
    status VARCHAR(20) DEFAULT 'active',
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS optimizer_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    optimizer_type VARCHAR(50) NOT NULL COMMENT 'SGD/Adam/AdamW',
    learning_rate FLOAT DEFAULT 0.01,
    momentum FLOAT DEFAULT 0.937,
    weight_decay FLOAT DEFAULT 0.0005,
    gradient_clip FLOAT DEFAULT 10.0,
    adaptive_optimization TINYINT DEFAULT 0,
    lr_schedule VARCHAR(50) DEFAULT 'cosine',
    warmup_epochs INT DEFAULT 3,
    version VARCHAR(50),
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS training_parameters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    batch_size INT DEFAULT 16,
    epochs INT DEFAULT 100,
    warmup_epochs INT DEFAULT 3,
    early_stop_patience INT DEFAULT 50,
    lr_strategy VARCHAR(50) DEFAULT 'cosine',
    initial_lr FLOAT DEFAULT 0.01,
    weight_decay FLOAT DEFAULT 0.0005,
    gradient_clip FLOAT DEFAULT 10.0,
    mixed_precision TINYINT DEFAULT 1,
    device_type VARCHAR(20) DEFAULT 'cuda',
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS training_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(200) NOT NULL,
    model_version VARCHAR(100),
    device_type VARCHAR(20) DEFAULT 'cuda',
    status VARCHAR(20) DEFAULT 'pending' COMMENT 'pending/running/completed/failed',
    start_time DATETIME,
    end_time DATETIME,
    progress INT DEFAULT 0 COMMENT '训练进度 0-100',
    log_path VARCHAR(500),
    config_snapshot JSON
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS training_monitoring (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(200),
    current_epoch INT DEFAULT 0,
    loss FLOAT,
    accuracy FLOAT,
    learning_rate FLOAT,
    status VARCHAR(20) DEFAULT 'running',
    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    gpu_usage FLOAT,
    memory_usage FLOAT,
    refresh_interval INT DEFAULT 5 COMMENT '刷新间隔秒'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS model_checkpoint (
    id INT AUTO_INCREMENT PRIMARY KEY,
    training_task_id INT,
    epoch INT,
    file_path VARCHAR(500),
    file_size BIGINT,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    model_status VARCHAR(20) DEFAULT 'saved',
    is_best_model TINYINT DEFAULT 0,
    val_accuracy FLOAT,
    loss FLOAT,
    training_time INT COMMENT '训练时长秒',
    FOREIGN KEY (training_task_id) REFERENCES training_tasks(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS model_evaluation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    training_task_id INT,
    test_dataset_id INT,
    `precision` FLOAT,
    `recall` FLOAT,
    mAP FLOAT,
    eval_status VARCHAR(20) DEFAULT 'pending',
    eval_time INT COMMENT '评估耗时秒',
    eval_datetime DATETIME DEFAULT CURRENT_TIMESTAMP,
    f1_score FLOAT,
    FOREIGN KEY (training_task_id) REFERENCES training_tasks(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS defect_visualization (
    id INT AUTO_INCREMENT PRIMARY KEY,
    image_id INT,
    defect_count INT DEFAULT 0,
    heatmap_path VARCHAR(500),
    visualization_result_path VARCHAR(500),
    status VARCHAR(20) DEFAULT 'pending',
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (image_id) REFERENCES raw_images(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
