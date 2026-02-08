from functools import wraps
from flask import jsonify, request
from ..extensions import db

def handle_db_errors(f):
    """数据库操作错误处理装饰器"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': f'Database error: {str(e)}'}), 500
    return wrapper

def validate_upload_file(f):
    """文件上传验证装饰器"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'project_file' not in request.files:
            return jsonify({'error': '未选择文件'}), 400
        if not request.files['project_file'].filename.lower().endswith('.zip'):
            return jsonify({'error': '仅支持ZIP格式'}), 400
        return f(*args, **kwargs)
    return wrapper