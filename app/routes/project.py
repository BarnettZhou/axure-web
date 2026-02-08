from flask import Blueprint, send_from_directory, current_app
import os

project_bp = Blueprint('project', __name__)

# 项目页面
@project_bp.route('/projects/<string:object_id>/')
def project_index(object_id):
    """处理项目首页"""
    return send_from_directory(
        os.path.join(current_app.config['PROJECTS_DIR'], object_id), 
        'start.html'
    )

# 项目资源文件
@project_bp.route('/projects/<string:object_id>/<path:filename>')
def project_files(object_id, filename):
    """访问项目资源文件"""
    return send_from_directory(
        os.path.join(current_app.config['PROJECTS_DIR'], str(object_id)), 
        filename
    )
