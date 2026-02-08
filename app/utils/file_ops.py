import os
import shutil
import zipfile
from pathlib import Path
from typing import Optional

def find_deepest_index(root_dir: Path) -> Optional[Path]:
    """递归查找最深层包含index.html的目录"""
    index_path = None
    for current_dir, dirs, files in os.walk(root_dir):
        current_path = Path(current_dir)
        if 'index.html' in files:
            candidate = current_path / 'index.html'
            if not index_path or len(candidate.parent.parts) > len(index_path.parts):
                index_path = candidate.parent
    return index_path

def safe_extract_zip(zip_path: Path, extract_to: Path):
    """安全解压ZIP文件"""
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)

def cleanup_directory(dir_path: Path):
    """安全清理目录"""
    if os.path.exists(dir_path):
        shutil.rmtree(dir_path)

def cleanup_file(file_path: Path):
    """安全清理文件"""
    if os.path.exists(file_path):
        os.remove(file_path)

def sync_directories(src_dir: str, dst_dir: str):
    """
    将源目录完全覆盖目标目录（先删除目标目录再复制）
    
    :param src_dir: 源目录路径，必须存在且为目录
    :param dst_dir: 目标目录路径，将被覆盖或创建
    :raises ValueError: 如果源目录不存在或不是目录
    """
    # 校验源目录有效性
    if not os.path.isdir(src_dir):
        raise ValueError(f"源目录不存在或不是目录: {src_dir}")
    
    # 删除目标目录（如果存在）
    if os.path.exists(dst_dir):
        shutil.rmtree(dst_dir)
    
    # 复制整个目录结构（推荐保留元数据）
    shutil.copytree(src_dir, dst_dir, symlinks=True, copy_function=shutil.copy2)
