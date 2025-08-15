# AI视频剪辑工具

一个基于AI技术的视频剪辑应用，支持根据时间戳精确剪辑视频，保证无损质量，提供完整的API接口。

## 🌟 主要特性

- ✅ **无损视频剪辑**: 使用FFmpeg的stream copy模式，不重新编码，保持原始质量
- ✅ **精确时间控制**: 支持0.1秒精度的时间戳剪辑
- ✅ **多格式支持**: 支持MP4、AVI、MOV、MKV等主流视频格式
- ✅ **现代化界面**: React + Tailwind CSS构建的响应式Web界面
- ✅ **完整API**: RESTful API接口，方便集成到其他系统
- ✅ **高性能**: 无需重新编码，剪辑速度极快
- ✅ **安全可靠**: 完善的错误处理和文件管理

## 🚀 在线体验

**应用地址**: https://y0h0i3cmzy8m.manus.space

## 📖 使用方法

### Web界面使用

1. **上传视频**: 点击"选择文件"按钮，选择要剪辑的视频文件（最大500MB）
2. **查看信息**: 上传成功后，系统会显示视频的基本信息（时长、分辨率、帧率等）
3. **选择时间段**: 使用时间轴滑块或输入框精确设置开始和结束时间
4. **开始剪辑**: 点击"开始剪辑"按钮，系统会进行无损剪辑
5. **下载结果**: 剪辑完成后，点击"下载"按钮获取剪辑后的视频

### API接口使用

#### 1. 上传视频
```bash
curl -X POST -F "video=@your_video.mp4" https://y0h0i3cmzy8m.manus.space/api/video/upload
```

#### 2. 剪辑视频
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"filename":"uploaded_filename.mp4","start_time":5.0,"end_time":15.0}' \
  https://y0h0i3cmzy8m.manus.space/api/video/clip
```

#### 3. 下载剪辑后的视频
```bash
curl -O https://y0h0i3cmzy8m.manus.space/api/video/download/clip_filename.mp4?type=output
```

## 📋 API文档

### 基础信息
- **基础URL**: `https://y0h0i3cmzy8m.manus.space/api/video`
- **请求格式**: JSON
- **响应格式**: JSON

### 接口列表

#### 1. 健康检查
- **URL**: `GET /health`
- **描述**: 检查服务状态
- **响应**:
```json
{
  "status": "healthy",
  "service": "video-editor-api",
  "version": "1.0.0"
}
```

#### 2. 上传视频
- **URL**: `POST /upload`
- **描述**: 上传视频文件
- **请求**: `multipart/form-data`
  - `video`: 视频文件
- **响应**:
```json
{
  "message": "文件上传成功",
  "file_info": {
    "file_id": "unique_id",
    "original_filename": "video.mp4",
    "saved_filename": "unique_video.mp4",
    "file_size": 1234567,
    "upload_time": "2025-08-14T06:12:32.094626"
  },
  "video_info": {
    "duration": 20.0,
    "width": 1920,
    "height": 1080,
    "fps": 30.0,
    "codec": "h264"
  }
}
```

#### 3. 获取视频信息
- **URL**: `GET /info/<filename>`
- **描述**: 获取已上传视频的详细信息
- **响应**: 包含视频信息和文件信息

#### 4. 剪辑视频
- **URL**: `POST /clip`
- **描述**: 剪辑视频片段
- **请求体**:
```json
{
  "filename": "uploaded_filename.mp4",
  "start_time": 5.0,
  "end_time": 15.0,
  "output_filename": "custom_name.mp4" // 可选
}
```
- **响应**:
```json
{
  "message": "视频剪辑成功",
  "input_file": "input_filename.mp4",
  "output_file": "output_filename.mp4",
  "clip_info": {
    "start_time": 5.0,
    "end_time": 15.0,
    "duration": 10.0
  },
  "output_info": {
    "file_size": 2345678,
    "created_time": "2025-08-14T06:15:30.123456"
  }
}
```

#### 5. 下载文件
- **URL**: `GET /download/<filename>`
- **描述**: 下载视频文件
- **参数**: 
  - `type`: `input` 或 `output` (默认为 `output`)
- **响应**: 文件流

#### 6. 文件列表
- **URL**: `GET /files`
- **描述**: 获取文件列表
- **参数**:
  - `type`: `input` 或 `output` (默认为 `input`)
- **响应**:
```json
{
  "files": [
    {
      "filename": "video.mp4",
      "file_size": 1234567,
      "created_time": "2025-08-14T06:12:32.094626"
    }
  ],
  "count": 1,
  "type": "input"
}
```

#### 7. 删除文件
- **URL**: `DELETE /delete/<filename>`
- **描述**: 删除指定文件
- **参数**:
  - `type`: `input` 或 `output` (默认为 `input`)

#### 8. 清理文件
- **URL**: `POST /cleanup`
- **描述**: 清理旧文件
- **请求体**:
```json
{
  "max_age_hours": 24  // 可选，默认24小时
}
```

#### 9. 系统状态
- **URL**: `GET /status`
- **描述**: 获取系统状态信息
- **响应**:
```json
{
  "status": "running",
  "disk_usage": {
    "total_space": 1000000000,
    "free_space": 800000000,
    "usage_percentage": 20.0
  },
  "file_counts": {
    "input": 5,
    "output": 3
  },
  "supported_formats": [".mp4", ".avi", ".mov", ".mkv"]
}
```

## 🛠️ 技术架构

### 后端技术栈
- **Python 3.11**: 主要开发语言
- **Flask**: Web框架
- **FFmpeg**: 视频处理引擎
- **ffmpeg-python**: Python FFmpeg绑定

### 前端技术栈
- **React 18**: 前端框架
- **Tailwind CSS**: 样式框架
- **Framer Motion**: 动画库
- **Lucide Icons**: 图标库

### 核心特性
- **无损剪辑**: 使用FFmpeg的`-c copy`参数避免重新编码
- **CORS支持**: 允许跨域请求
- **文件管理**: 自动文件清理和存储管理
- **错误处理**: 完善的异常处理机制

## 📝 使用示例

### Python示例
```python
import requests

# 上传视频
with open('video.mp4', 'rb') as f:
    response = requests.post(
        'https://y0h0i3cmzy8m.manus.space/api/video/upload',
        files={'video': f}
    )
    result = response.json()
    filename = result['file_info']['saved_filename']

# 剪辑视频
clip_data = {
    'filename': filename,
    'start_time': 10.0,
    'end_time': 30.0
}
response = requests.post(
    'https://y0h0i3cmzy8m.manus.space/api/video/clip',
    json=clip_data
)
clip_result = response.json()

# 下载剪辑后的视频
output_filename = clip_result['output_file']
response = requests.get(
    f'https://y0h0i3cmzy8m.manus.space/api/video/download/{output_filename}?type=output'
)
with open('clipped_video.mp4', 'wb') as f:
    f.write(response.content)
```

### JavaScript示例
```javascript
// 上传视频
const formData = new FormData();
formData.append('video', videoFile);

const uploadResponse = await fetch('/api/video/upload', {
    method: 'POST',
    body: formData
});
const uploadResult = await uploadResponse.json();

// 剪辑视频
const clipData = {
    filename: uploadResult.file_info.saved_filename,
    start_time: 5.0,
    end_time: 15.0
};

const clipResponse = await fetch('/api/video/clip', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(clipData)
});
const clipResult = await clipResponse.json();

// 下载链接
const downloadUrl = `/api/video/download/${clipResult.output_file}?type=output`;
```

## 🔧 本地开发

### 环境要求
- Python 3.11+
- FFmpeg 4.4+
- Node.js 20+ (用于前端开发)

### 安装步骤
1. 克隆项目
2. 安装Python依赖: `pip install -r requirements.txt`
3. 安装FFmpeg: `sudo apt install ffmpeg`
4. 启动应用: `python src/main.py`

### 前端开发
1. 进入前端目录: `cd frontend`
2. 安装依赖: `pnpm install`
3. 启动开发服务器: `pnpm run dev`
4. 构建生产版本: `pnpm run build`

## 📊 性能指标

- **剪辑速度**: 极快（无需重新编码）
- **支持文件大小**: 最大500MB
- **支持时长**: 无限制
- **精度**: 0.1秒
- **质量**: 无损（100%保持原始质量）

## 🔒 安全特性

- 文件类型验证
- 文件大小限制
- 安全文件名处理
- 自动文件清理
- 错误信息过滤

## 📞 支持

如有问题或建议，请联系开发团队。

## 📄 许可证

本项目采用MIT许可证。

---

**Made with ❤️ by Manus AI**

