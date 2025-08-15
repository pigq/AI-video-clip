import os
import uuid
import shutil
import tempfile
from datetime import datetime, timedelta
from typing import Optional, List
import logging
from werkzeug.utils import secure_filename

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FileManager:
    """文件管理器类，负责文件上传、存储和清理"""
    
    def __init__(self, upload_dir: str = None, max_file_size: int = 500 * 1024 * 1024):
        """
        初始化文件管理器
        
        Args:
            upload_dir: 上传文件存储目录
            max_file_size: 最大文件大小（字节），默认500MB
        """
        self.upload_dir = upload_dir or os.path.join(tempfile.gettempdir(), 'video_uploads')
        self.max_file_size = max_file_size
        
        # 创建上传目录
        os.makedirs(self.upload_dir, exist_ok=True)
        
        # 创建子目录
        self.input_dir = os.path.join(self.upload_dir, 'inputs')
        self.output_dir = os.path.join(self.upload_dir, 'outputs')
        os.makedirs(self.input_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        
        logger.info(f"文件管理器初始化完成，上传目录: {self.upload_dir}")
    
    def save_uploaded_file(self, file, filename: str = None) -> dict:
        """
        保存上传的文件
        
        Args:
            file: 上传的文件对象
            filename: 自定义文件名（可选）
            
        Returns:
            包含文件信息的字典
        """
        try:
            # 检查文件大小
            file.seek(0, 2)  # 移动到文件末尾
            file_size = file.tell()
            file.seek(0)  # 重置到文件开头
            
            if file_size > self.max_file_size:
                raise ValueError(f"文件大小超过限制 ({self.max_file_size / 1024 / 1024:.1f}MB)")
            
            # 生成安全的文件名
            if not filename:
                filename = file.filename
            
            if not filename:
                raise ValueError("文件名不能为空")
            
            # 确保文件名安全
            secure_name = secure_filename(filename)
            if not secure_name:
                raise ValueError("无效的文件名")
            
            # 生成唯一文件名
            file_ext = os.path.splitext(secure_name)[1]
            unique_filename = f"{uuid.uuid4().hex[:8]}_{secure_name}"
            file_path = os.path.join(self.input_dir, unique_filename)
            
            # 保存文件
            file.save(file_path)
            
            file_info = {
                'file_id': uuid.uuid4().hex,
                'original_filename': filename,
                'saved_filename': unique_filename,
                'file_path': file_path,
                'file_size': file_size,
                'upload_time': datetime.now().isoformat(),
                'file_type': file_ext.lower()
            }
            
            logger.info(f"文件保存成功: {filename} -> {file_path}")
            return file_info
            
        except Exception as e:
            logger.error(f"文件保存失败: {str(e)}")
            raise
    
    def get_file_path(self, filename: str, file_type: str = 'input') -> str:
        """
        获取文件完整路径
        
        Args:
            filename: 文件名
            file_type: 文件类型 ('input' 或 'output')
            
        Returns:
            文件完整路径
        """
        if file_type == 'input':
            return os.path.join(self.input_dir, filename)
        elif file_type == 'output':
            return os.path.join(self.output_dir, filename)
        else:
            raise ValueError("file_type 必须是 'input' 或 'output'")
    
    def file_exists(self, filename: str, file_type: str = 'input') -> bool:
        """
        检查文件是否存在
        
        Args:
            filename: 文件名
            file_type: 文件类型 ('input' 或 'output')
            
        Returns:
            文件是否存在
        """
        file_path = self.get_file_path(filename, file_type)
        return os.path.exists(file_path)
    
    def get_file_info(self, file_path: str) -> dict:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            stat = os.stat(file_path)
            return {
                'file_path': file_path,
                'filename': os.path.basename(file_path),
                'file_size': stat.st_size,
                'created_time': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat()
            }
        except Exception as e:
            logger.error(f"获取文件信息失败: {str(e)}")
            raise
    
    def list_files(self, file_type: str = 'input', pattern: str = None) -> List[dict]:
        """
        列出目录中的文件
        
        Args:
            file_type: 文件类型 ('input' 或 'output')
            pattern: 文件名模式（可选）
            
        Returns:
            文件信息列表
        """
        try:
            if file_type == 'input':
                directory = self.input_dir
            elif file_type == 'output':
                directory = self.output_dir
            else:
                raise ValueError("file_type 必须是 'input' 或 'output'")
            
            files = []
            for filename in os.listdir(directory):
                if pattern and pattern not in filename:
                    continue
                
                file_path = os.path.join(directory, filename)
                if os.path.isfile(file_path):
                    files.append(self.get_file_info(file_path))
            
            return sorted(files, key=lambda x: x['modified_time'], reverse=True)
            
        except Exception as e:
            logger.error(f"列出文件失败: {str(e)}")
            raise
    
    def delete_file(self, filename: str, file_type: str = 'input') -> bool:
        """
        删除文件
        
        Args:
            filename: 文件名
            file_type: 文件类型 ('input' 或 'output')
            
        Returns:
            是否成功删除
        """
        try:
            file_path = self.get_file_path(filename, file_type)
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"文件删除成功: {file_path}")
                return True
            else:
                logger.warning(f"文件不存在: {file_path}")
                return False
        except Exception as e:
            logger.error(f"文件删除失败: {str(e)}")
            return False
    
    def cleanup_old_files(self, max_age_hours: int = 24) -> int:
        """
        清理旧文件
        
        Args:
            max_age_hours: 文件最大保留时间（小时）
            
        Returns:
            删除的文件数量
        """
        try:
            cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
            deleted_count = 0
            
            for directory in [self.input_dir, self.output_dir]:
                for filename in os.listdir(directory):
                    file_path = os.path.join(directory, filename)
                    if os.path.isfile(file_path):
                        file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                        if file_mtime < cutoff_time:
                            os.remove(file_path)
                            deleted_count += 1
                            logger.info(f"清理旧文件: {file_path}")
            
            logger.info(f"清理完成，删除了 {deleted_count} 个文件")
            return deleted_count
            
        except Exception as e:
            logger.error(f"清理文件失败: {str(e)}")
            return 0
    
    def get_disk_usage(self) -> dict:
        """
        获取磁盘使用情况
        
        Returns:
            磁盘使用信息
        """
        try:
            total, used, free = shutil.disk_usage(self.upload_dir)
            
            # 计算上传目录大小
            upload_size = 0
            for root, dirs, files in os.walk(self.upload_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    upload_size += os.path.getsize(file_path)
            
            return {
                'total_space': total,
                'used_space': used,
                'free_space': free,
                'upload_dir_size': upload_size,
                'usage_percentage': (used / total) * 100
            }
        except Exception as e:
            logger.error(f"获取磁盘使用情况失败: {str(e)}")
            return {}

