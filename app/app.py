from flask import Flask, send_from_directory, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import shutil
import zipfile
import uuid
from datetime import datetime
from app import create_app
from .models import Project

app = create_app()

# app = Flask(__name__)
# projects_dir = os.path.join(os.path.dirname(__file__), 'projects')
# app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db = SQLAlchemy(app)

# # 上传文件临时目录及项目目录处理
# UPLOAD_TEMP = os.path.join(os.path.dirname(__file__), 'temp')
# PROJECTS_DIR = os.path.join(os.path.dirname(__file__), 'projects')
# os.makedirs(UPLOAD_TEMP, exist_ok=True)
# os.makedirs(PROJECTS_DIR, exist_ok=True)

# 网站首页
@app.route('/')
def web_index():
    """网站首页"""
    projects = Project.query.all()
    return render_template('index.html', projects=projects)

if __name__ == '__main__':
    app.run(host='0.0.0.0')
