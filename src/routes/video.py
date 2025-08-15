import os
import json
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
from src.video_processor import VideoProcessor
from src.file_manager import FileManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建蓝图
video_bp = Blueprint('video', __name__)

# 初始化处理器
upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'uploads')
video_processor = VideoProcessor(upload_dir)
file_manager = FileManager(upload_dir)

@video_bp.route('/upload', methods=['POST'])
def upload_video():
    """
    上传视频文件
    """
    try:
        if 'video' not in request.files:
            return jsonify({'error': '没有上传文件'}), 400
        
        file = request.files['video']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        # 检查文件格式
        if not video_processor.is_supported_format(file.filename):
            return jsonify({
                'error': '不支持的文件格式',
                'supported_formats': video_processor.get_supported_formats()
            }), 400
        
        # 保存文件
        file_info = file_manager.save_uploaded_file(file)
        
        # 获取视频信息
        video_info = video_processor.get_video_info(file_info['file_path'])
        
        response_data = {
            'message': '文件上传成功',
            'file_info': file_info,
            'video_info': video_info
        }
        
        logger.info(f"视频上传成功: {file_info['original_filename']}")
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"视频上传失败: {str(e)}")
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

@video_bp.route('/info/<filename>', methods=['GET'])
def get_video_info(filename):
    """
    获取视频信息
    """
    try:
        file_path = file_manager.get_file_path(filename, 'input')
        
        if not os.path.exists(file_path):
            return jsonify({'error': '文件不存在'}), 404
        
        video_info = video_processor.get_video_info(file_path)
        file_info = file_manager.get_file_info(file_path)
        
        response_data = {
            'video_info': video_info,
            'file_info': file_info
        }
        
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"获取视频信息失败: {str(e)}")
        return jsonify({'error': f'获取信息失败: {str(e)}'}), 500

@video_bp.route('/clip', methods=['POST'])
def clip_video():
    """
    剪辑视频
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        # 验证必需参数
        required_fields = ['filename', 'start_time', 'end_time']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'缺少必需参数: {field}'}), 400
        
        filename = data['filename']
        start_time = float(data['start_time'])
        end_time = float(data['end_time'])
        output_filename = data.get('output_filename')
        
        # 检查输入文件是否存在
        input_path = file_manager.get_file_path(filename, 'input')
        if not os.path.exists(input_path):
            return jsonify({'error': '输入文件不存在'}), 404
        
        # 执行视频剪辑
        output_path = video_processor.clip_video(
            input_path, start_time, end_time, output_filename
        )
        
        # 移动输出文件到输出目录
        output_filename = os.path.basename(output_path)
        final_output_path = file_manager.get_file_path(output_filename, 'output')
        os.rename(output_path, final_output_path)
        
        # 获取输出文件信息
        output_info = file_manager.get_file_info(final_output_path)
        output_video_info = video_processor.get_video_info(final_output_path)
        
        response_data = {
            'message': '视频剪辑成功',
            'input_file': filename,
            'output_file': output_filename,
            'clip_info': {
                'start_time': start_time,
                'end_time': end_time,
                'duration': end_time - start_time
            },
            'output_info': output_info,
            'output_video_info': output_video_info
        }
        
        logger.info(f"视频剪辑成功: {filename} -> {output_filename}")
        return jsonify(response_data), 200
        
    except ValueError as e:
        logger.error(f"参数错误: {str(e)}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"视频剪辑失败: {str(e)}")
        return jsonify({'error': f'剪辑失败: {str(e)}'}), 500

@video_bp.route('/download/<filename>', methods=['GET'])
def download_video(filename):
    """
    下载视频文件
    """
    try:
        file_type = request.args.get('type', 'output')  # 默认下载输出文件
        
        if file_type not in ['input', 'output']:
            return jsonify({'error': '无效的文件类型'}), 400
        
        file_path = file_manager.get_file_path(filename, file_type)
        
        if not os.path.exists(file_path):
            return jsonify({'error': '文件不存在'}), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        logger.error(f"文件下载失败: {str(e)}")
        return jsonify({'error': f'下载失败: {str(e)}'}), 500

@video_bp.route('/files', methods=['GET'])
def list_files():
    """
    列出文件
    """
    try:
        file_type = request.args.get('type', 'input')
        
        if file_type not in ['input', 'output']:
            return jsonify({'error': '无效的文件类型'}), 400
        
        files = file_manager.list_files(file_type)
        
        return jsonify({
            'files': files,
            'count': len(files),
            'type': file_type
        }), 200
        
    except Exception as e:
        logger.error(f"列出文件失败: {str(e)}")
        return jsonify({'error': f'获取文件列表失败: {str(e)}'}), 500

@video_bp.route('/delete/<filename>', methods=['DELETE'])
def delete_file(filename):
    """
    删除文件
    """
    try:
        file_type = request.args.get('type', 'input')
        
        if file_type not in ['input', 'output']:
            return jsonify({'error': '无效的文件类型'}), 400
        
        success = file_manager.delete_file(filename, file_type)
        
        if success:
            return jsonify({'message': '文件删除成功'}), 200
        else:
            return jsonify({'error': '文件不存在或删除失败'}), 404
            
    except Exception as e:
        logger.error(f"文件删除失败: {str(e)}")
        return jsonify({'error': f'删除失败: {str(e)}'}), 500

@video_bp.route('/cleanup', methods=['POST'])
def cleanup_files():
    """
    清理旧文件
    """
    try:
        data = request.get_json() or {}
        max_age_hours = data.get('max_age_hours', 24)
        
        deleted_count = file_manager.cleanup_old_files(max_age_hours)
        
        return jsonify({
            'message': '清理完成',
            'deleted_count': deleted_count
        }), 200
        
    except Exception as e:
        logger.error(f"文件清理失败: {str(e)}")
        return jsonify({'error': f'清理失败: {str(e)}'}), 500

@video_bp.route('/status', methods=['GET'])
def get_status():
    """
    获取系统状态
    """
    try:
        disk_usage = file_manager.get_disk_usage()
        input_files = file_manager.list_files('input')
        output_files = file_manager.list_files('output')
        
        return jsonify({
            'status': 'running',
            'disk_usage': disk_usage,
            'file_counts': {
                'input': len(input_files),
                'output': len(output_files)
            },
            'supported_formats': video_processor.get_supported_formats()
        }), 200
        
    except Exception as e:
        logger.error(f"获取状态失败: {str(e)}")
        return jsonify({'error': f'获取状态失败: {str(e)}'}), 500

@video_bp.route('/health', methods=['GET'])
def health_check():
    """
    健康检查
    """
    return jsonify({
        'status': 'healthy',
        'service': 'video-editor-api',
        'version': '1.0.0'
    }), 200

