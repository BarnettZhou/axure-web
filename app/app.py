from flask import Flask, send_from_directory
import os

app = Flask(__name__)
projects_dir = os.path.join(os.path.dirname(__file__), 'projects')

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
