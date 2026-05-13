from flask import Flask, render_template
from flask_cors import CORS
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# 注册所有Blueprint
from routes.raw_images import bp as raw_images_bp
from routes.image_preprocessing import bp as preprocessing_bp
from routes.defect_annotation import bp as annotation_bp
from routes.dataset_division import bp as dataset_bp
from routes.data_augmentation import bp as augmentation_bp
from routes.model_architecture import bp as model_arch_bp
from routes.attention_integration import bp as attention_bp
from routes.loss_function import bp as loss_bp
from routes.optimizer_config import bp as optimizer_bp
from routes.training_parameters import bp as train_params_bp
from routes.training_tasks import bp as train_tasks_bp
from routes.training_monitoring import bp as monitoring_bp
from routes.model_checkpoint import bp as checkpoint_bp
from routes.model_evaluation import bp as evaluation_bp
from routes.defect_visualization import bp as visualization_bp
from routes.upload import bp as upload_bp

app.register_blueprint(raw_images_bp)
app.register_blueprint(preprocessing_bp)
app.register_blueprint(annotation_bp)
app.register_blueprint(dataset_bp)
app.register_blueprint(augmentation_bp)
app.register_blueprint(model_arch_bp)
app.register_blueprint(attention_bp)
app.register_blueprint(loss_bp)
app.register_blueprint(optimizer_bp)
app.register_blueprint(train_params_bp)
app.register_blueprint(train_tasks_bp)
app.register_blueprint(monitoring_bp)
app.register_blueprint(checkpoint_bp)
app.register_blueprint(evaluation_bp)
app.register_blueprint(visualization_bp)
app.register_blueprint(upload_bp)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/<page>')
def page(page):
    return render_template(f'{page}.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=Config.DEBUG)
