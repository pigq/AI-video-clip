import os
import ffmpeg
import tempfile
import uuid
from typing import Tuple, Optional
import logging
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoProcessor:
    """视频处理器类，负责视频剪辑和格式处理"""
    
    def __init__(self, upload_dir: str = None):
        """
        初始化视频处理器
        
        Args:
            upload_dir: 上传文件存储目录
        """
        self.upload_dir = upload_dir or tempfile.gettempdir()
        os.makedirs(self.upload_dir, exist_ok=True)
        
        # 解析 ffmpeg/ffprobe 可执行文件路径（优先环境变量，兼容常见 Windows 安装路径，PATH 查找，最后回退命令名）
        self.ffmpeg_bin = os.environ.get('FFMPEG_BIN')
        self.ffprobe_bin = os.environ.get('FFPROBE_BIN')
        if os.name == 'nt':
            default_ffmpeg = r"C:\\ffmpeg\\bin\\ffmpeg.exe"
            default_ffprobe = r"C:\\ffmpeg\\bin\\ffprobe.exe"
            if not self.ffmpeg_bin and os.path.exists(default_ffmpeg):
                self.ffmpeg_bin = default_ffmpeg
            if not self.ffprobe_bin and os.path.exists(default_ffprobe):
                self.ffprobe_bin = default_ffprobe
        # 尝试通过 PATH 自动解析
        if not self.ffmpeg_bin:
            which_ffmpeg = shutil.which('ffmpeg')
            if which_ffmpeg:
                self.ffmpeg_bin = which_ffmpeg
        if not self.ffprobe_bin:
            which_ffprobe = shutil.which('ffprobe')
            if which_ffprobe:
                self.ffprobe_bin = which_ffprobe
        # 最后回退到命令名
        self.ffmpeg_bin = self.ffmpeg_bin or 'ffmpeg'
        self.ffprobe_bin = self.ffprobe_bin or 'ffprobe'
        
        logger.info(f"FFmpeg 配置: ffmpeg_bin={self.ffmpeg_bin}, ffprobe_bin={self.ffprobe_bin}")
        
        # 运行时可用性提醒（不阻断启动）
        if not shutil.which(os.path.basename(self.ffmpeg_bin)) and not os.path.exists(self.ffmpeg_bin):
            logger.warning("未检测到可用的 ffmpeg 可执行文件。请安装 FFmpeg 或设置 FFMPEG_BIN，或在 PATH 中配置。")
        if not shutil.which(os.path.basename(self.ffprobe_bin)) and not os.path.exists(self.ffprobe_bin):
            logger.warning("未检测到可用的 ffprobe 可执行文件。获取视频信息将失败。请安装 FFmpeg 或设置 FFPROBE_BIN，或在 PATH 中配置。")

    def get_video_info(self, video_path: str) -> dict:
        """
        获取视频信息
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            包含视频信息的字典
        """
        try:
            if not os.path.exists(video_path):
                raise FileNotFoundError(f"视频文件不存在: {video_path}")
            
            # 使用指定的 ffprobe 可执行文件
            probe = ffmpeg.probe(video_path, cmd=self.ffprobe_bin)
            video_stream = next((stream for stream in probe['streams'] 
                               if stream['codec_type'] == 'video'), None)
            
            if not video_stream:
                raise ValueError("未找到视频流")
            
            duration = float(probe['format']['duration'])
            width = int(video_stream['width'])
            height = int(video_stream['height'])
            fps = eval(video_stream['r_frame_rate'])
            codec = video_stream['codec_name']
            
            return {
                'duration': duration,
                'width': width,
                'height': height,
                'fps': fps,
                'codec': codec,
                'format': probe['format']['format_name']
            }
        except Exception as e:
            logger.error(f"获取视频信息失败: {str(e)}")
            raise
    
    def validate_time_range(self, start_time: float, end_time: float, 
                          video_duration: float) -> bool:
        """
        验证时间范围是否有效
        
        Args:
            start_time: 开始时间（秒）
            end_time: 结束时间（秒）
            video_duration: 视频总时长（秒）
            
        Returns:
            是否有效
        """
        if start_time < 0 or end_time < 0:
            return False
        if start_time >= end_time:
            return False
        if end_time > video_duration:
            return False
        return True
    
    def clip_video(self, input_path: str, start_time: float, end_time: float, 
                   output_filename: str = None) -> str:
        """
        剪辑视频片段（无损剪辑）
        
        Args:
            input_path: 输入视频路径
            start_time: 开始时间（秒）
            end_time: 结束时间（秒）
            output_filename: 输出文件名（可选）
            
        Returns:
            输出文件路径
        """
        try:
            # 获取视频信息
            video_info = self.get_video_info(input_path)
            
            # 验证时间范围
            if not self.validate_time_range(start_time, end_time, video_info['duration']):
                raise ValueError(f"无效的时间范围: {start_time}-{end_time}秒，视频总长度: {video_info['duration']}秒")
            
            # 生成输出文件名
            if not output_filename:
                file_ext = os.path.splitext(input_path)[1]
                output_filename = f"clip_{uuid.uuid4().hex[:8]}{file_ext}"
            
            output_path = os.path.join(self.upload_dir, output_filename)
            
            # 计算剪辑时长
            duration = end_time - start_time
            
            # 使用FFmpeg进行无损剪辑，显式传入 ffmpeg 可执行文件
            (
                ffmpeg
                .input(input_path, ss=start_time, t=duration)
                .output(output_path, c='copy', avoid_negative_ts='make_zero')
                .overwrite_output()
                .run(cmd=self.ffmpeg_bin, quiet=True, capture_stdout=True)
            )
            
            logger.info(f"视频剪辑成功: {input_path} -> {output_path}")
            logger.info(f"剪辑时间范围: {start_time}s - {end_time}s")
            
            return output_path
            
        except ffmpeg.Error as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            logger.error(f"FFmpeg错误: {error_msg}")
            raise Exception(f"视频剪辑失败: {error_msg}")
        except Exception as e:
            logger.error(f"视频剪辑失败: {str(e)}")
            raise
    
    def get_supported_formats(self) -> list:
        """
        获取支持的视频格式列表
        
        Returns:
            支持的格式列表
        """
        return ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v']
    
    def is_supported_format(self, filename: str) -> bool:
        """
        检查文件格式是否支持
        
        Args:
            filename: 文件名
            
        Returns:
            是否支持
        """
        ext = os.path.splitext(filename.lower())[1]
        return ext in self.get_supported_formats()
    
    def cleanup_file(self, file_path: str) -> bool:
        """
        清理临时文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否成功删除
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"已删除文件: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"删除文件失败: {str(e)}")
            return False

