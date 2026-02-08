from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from ..models import Project, generate_object_id
from ..utils.file_ops import find_deepest_index, safe_extract_zip, cleanup_directory, cleanup_file, sync_directories
from ..utils.decorators import validate_upload_file
from ..extensions import db
import os

management_bp = Blueprint('management', __name__, url_prefix='/management')

@management_bp.route('/upload', methods=['POST'])
@validate_upload_file
def upload_project():
    """上传项目文件"""
    config = current_app.config
    file = request.files['project_file']
    project_name = request.form.get('project_name', '').strip()
    object_id = generate_object_id()
    temp_zip = os.path.join(config['UPLOAD_TEMP'], f"{object_id}.zip")  # 临时文件路径
    extract_path = os.path.join(config['UPLOAD_TEMP'], object_id)       # 解压目录路径
    project_dir = os.path.join(config['PROJECTS_DIR'], object_id)       # 项目目录路径

    try:
        # 保存并解压文件
        file.save(temp_zip)
        safe_extract_zip(temp_zip, extract_path)

        # 验证文件结构
        source_dir = find_deepest_index(extract_path)
        if not source_dir:
            cleanup_directory(extract_path)
            cleanup_file(temp_zip)
            return jsonify({'error': '压缩包内必须包含index.html'}), 400

        # 复制文件到项目目录
        sync_directories(source_dir, project_dir)

        # 创建数据库记录
        new_project = Project(
            name=project_name,
            object_id=object_id,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(new_project)
        db.session.commit()

        # 清理临时文件及目录
        cleanup_file(temp_zip)
        cleanup_directory(extract_path)

        return jsonify({'success': True, 'objectid': object_id})
    
    except Exception as e:
        # 错误处理
        if 'new_project' in locals():
            db.session.rollback()
        cleanup_directory(extract_path)
        cleanup_file(temp_zip)
            
        return jsonify({'error': str(e)}), 500

@management_bp.route('/update', methods=['POST'])
@validate_upload_file
def update_project():
    """更新项目文件"""
    config = current_app.config
    file = request.files['project_file']
    object_id = request.form.get('object_id')
    temp_object_id = generate_object_id()
    temp_zip = os.path.join(config['UPLOAD_TEMP'], f"{temp_object_id}.zip") # 临时文件路径
    extract_path = os.path.join(config['UPLOAD_TEMP'], temp_object_id)      # 解压目录路径
    project_dir = os.path.join(config['PROJECTS_DIR'], object_id)           # 项目目录路径

    try:
        # 校验object_id有效性（查看是否存在有效目录）
        if not object_id or not os.path.exists(project_dir):
            return jsonify({'error': '无效的项目ID'}), 400

        # 校验object_id有效性（查看是否存在有效记录）
        project = Project.query.filter_by(object_id=object_id).first()
        if not project:
            return jsonify({'error': '无效的项目ID'}), 400

        # 保存并解压文件
        file.save(temp_zip)
        safe_extract_zip(temp_zip, extract_path)

        # 验证文件结构
        source_dir = find_deepest_index(extract_path)
        if not source_dir:
            cleanup_directory(extract_path)
            cleanup_file(temp_zip)
            return jsonify({'error': '压缩包内必须包含index.html'}), 400

        # 复制文件到项目目录（覆盖原有文件）
        sync_directories(source_dir, project_dir)

        # 更新数据库
        project.updated_at = datetime.now()
        db.session.commit()

        # 清理临时文件及目录
        cleanup_file(temp_zip)
        cleanup_directory(extract_path)

        return jsonify({'success': True,'objectid': object_id})
    except Exception as e:
        cleanup_directory(extract_path)
        cleanup_file(temp_zip)
        return jsonify({'error': str(e)}), 500
    

@management_bp.route('/rename', methods=['POST'])
def rename_project():
    """重命名项目"""
    try:
        data = request.form
        object_id = data.get('project_id')
        name = data.get('name').strip()

        # 验证参数
        if not object_id:
            return jsonify({'error': '缺少项目ID'}), 400
            
        if not name:
            return jsonify({'error': '项目名称不能为空'}), 400

        # 数据库操作
        project = Project.query.filter_by(object_id=object_id).first()
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        project.name = name
        db.session.commit()

        return jsonify({
            'success': True,
            'objectid': object_id,
            'name': name
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500