import os

# 配置类
class Config:
    
    # Flask配置
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 文件存储配置
    BASE_DIR = os.path.dirname(__file__)
    UPLOAD_TEMP = os.path.join(BASE_DIR, 'temp')
    PROJECTS_DIR = os.path.join(BASE_DIR, 'projects')

    @classmethod
    def init_dirs(cls):
        os.makedirs(cls.UPLOAD_TEMP, exist_ok=True)
        os.makedirs(cls.PROJECTS_DIR, exist_ok=True)

Config.init_dirs()