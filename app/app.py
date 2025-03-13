from flask import Flask, send_from_directory, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
projects_dir = os.path.join(os.path.dirname(__file__), 'projects')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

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

@app.route('/')
def web_index():
    """网站首页"""
    projects = Project.query.all()
    return render_template('index.html', projects=projects)

@app.route('/projects/<string:object_id>/')
def project_index(object_id):
    """处理项目首页"""
    return send_from_directory(
        os.path.join(projects_dir, object_id), 
        'index.html'
    )

@app.route('/projects/<string:object_id>/<path:filename>')
def project_files(object_id, filename):
    """访问项目资源文件"""
    return send_from_directory(
        os.path.join(projects_dir, str(object_id)), 
        filename
    )

# @app.route('/projects/<string:object_id>/<path:filename>')
# def project_files(object_id, filename):
#     """处理项目资源文件"""
#     # 添加路径安全验证
#     if '../' in filename or not os.path.exists(os.path.join(projects_dir, object_id, filename)):
#         return "Invalid file path", 404
        
#     return send_from_directory(
#         os.path.join(projects_dir, object_id), 
#         filename
#     )

if __name__ == '__main__':
    app.run(host='0.0.0.0')
