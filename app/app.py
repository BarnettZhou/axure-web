from flask import Flask, send_from_directory, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import shutil
import zipfile
import uuid
from datetime import datetime

app = Flask(__name__)
projects_dir = os.path.join(os.path.dirname(__file__), 'projects')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 上传文件临时目录及项目目录处理
UPLOAD_TEMP = os.path.join(os.path.dirname(__file__), 'temp')
PROJECTS_DIR = os.path.join(os.path.dirname(__file__), 'projects')
os.makedirs(UPLOAD_TEMP, exist_ok=True)
os.makedirs(PROJECTS_DIR, exist_ok=True)

# 项目模型
class Project(db.Model):
    __tablename__ = 'projects'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.String(36), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

# 初始化数据库
with app.app_context():
    db.create_all()

# 网站首页
@app.route('/')
def web_index():
    """网站首页"""
    projects = Project.query.all()
    return render_template('index.html', projects=projects)

# 项目页面
@app.route('/projects/<string:object_id>/')
def project_index(object_id):
    """处理项目首页"""
    return send_from_directory(
        os.path.join(projects_dir, object_id), 
        'index.html'
    )

# 项目资源文件
@app.route('/projects/<string:object_id>/<path:filename>')
def project_files(object_id, filename):
    """访问项目资源文件"""
    return send_from_directory(
        os.path.join(projects_dir, str(object_id)), 
        filename
    )

# 上传项目文件
@app.route('/upload', methods=['POST'])
def upload_project():
    """上传项目文件"""
    try:
        # 验证表单数据
        if 'project_file' not in request.files:
            return jsonify({'error': '未选择文件'}), 400
            
        file = request.files['project_file']
        project_name = request.form.get('project_name', '').strip()
        
        if not project_name:
            return jsonify({'error': '项目名称不能为空'}), 400
            
        if not file.filename.lower().endswith('.zip'):
            return jsonify({'error': '仅支持ZIP格式'}), 400

        # 生成唯一objectid
        object_id = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + uuid.uuid4().hex[:6]
        temp_path = os.path.join(UPLOAD_TEMP, f"{object_id}.zip")
        extract_path = os.path.join(PROJECTS_DIR, object_id)
        
        # 保存临时文件
        file.save(temp_path)
        
        # 解压文件
        with zipfile.ZipFile(temp_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        
        # 验证解压结果
        if not os.path.exists(os.path.join(extract_path, 'index.html')):
            raise ValueError('压缩包内必须包含index.html')
        
        # 写入数据库
        new_project = Project(
            name=project_name,
            object_id=object_id,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(new_project)
        db.session.commit()
        
        # 清理临时文件
        os.remove(temp_path)
        
        return jsonify({
            'success': True,
            'objectid': object_id
        })
        
    except Exception as e:
        # 错误处理
        if 'new_project' in locals():
            db.session.rollback()
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if os.path.exists(extract_path):
            shutil.rmtree(extract_path)
            
        return jsonify({'error': str(e)}), 500
    
@app.route('/update', methods=['POST'])
def update_project():
    try:
        # 验证请求数据
        if 'project_file' not in request.files:
            return jsonify({'error': '未选择文件'}), 400
            
        file = request.files['project_file']
        object_id = request.form.get('object_id')
        project_dir = os.path.join(PROJECTS_DIR, object_id)

        # 校验object_id有效性（查看是否存在有效目录）
        if not object_id or not os.path.exists(project_dir):
            return jsonify({'error': '无效的项目ID'}), 400
        
        # 校验object_id有效性（查看是否存在有效记录）
        project = Project.query.filter_by(objectid=object_id).first()
        if not project or not os.path.exists(project_dir):
            return jsonify({'error': '无效的项目ID'}), 400
            
        # 保存临时文件
        temp_path = os.path.join(UPLOAD_TEMP, f"update_{object_id}.zip")
        file.save(temp_path)

        # 清空原有文件
        shutil.rmtree(project_dir)
        os.makedirs(project_dir, exist_ok=True)

        # 解压新文件
        with zipfile.ZipFile(temp_path, 'r') as zip_ref:
            zip_ref.extractall(project_dir)

        # 验证解压结果
        if not os.path.exists(os.path.join(project_dir, 'index.html')):
            raise ValueError('压缩包内必须包含index.html')

        # 更新数据库
        project.updated_at = datetime.now()
        db.session.commit()

        # 清理临时文件
        os.remove(temp_path)

        return jsonify({
            'success': True,
            'objectid': object_id
        })
        
    except Exception as e:
        # 错误处理
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if os.path.exists(project_dir) and not os.listdir(project_dir):
            os.rmdir(project_dir)
            
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0')
