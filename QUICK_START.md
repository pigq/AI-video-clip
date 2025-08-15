# 🚀 快速开始指南

## 立即体验

**在线应用**: https://y0h0i3cmzy8m.manus.space

## 5分钟上手

### 1. 准备视频文件
- 支持格式: MP4, AVI, MOV, MKV等
- 文件大小: 最大500MB
- 建议时长: 任意长度

### 2. 使用Web界面

#### 步骤1: 上传视频
1. 访问 https://y0h0i3cmzy8m.manus.space
2. 点击"选择文件"按钮
3. 选择你的视频文件
4. 点击"上传"按钮

#### 步骤2: 设置剪辑时间
1. 查看视频信息（时长、分辨率等）
2. 使用滑块或输入框设置开始时间
3. 设置结束时间
4. 预览选择的时间段

#### 步骤3: 开始剪辑
1. 点击"开始剪辑"按钮
2. 等待处理完成（通常几秒钟）
3. 点击"下载"按钮获取剪辑后的视频

### 3. 使用API接口

#### 简单示例（使用curl）

```bash
# 1. 上传视频
curl -X POST -F "video=@your_video.mp4" \
  https://y0h0i3cmzy8m.manus.space/api/video/upload

# 2. 剪辑视频（假设上传后的文件名为 abc12345_your_video.mp4）
curl -X POST -H "Content-Type: application/json" \
  -d '{"filename":"abc12345_your_video.mp4","start_time":10.0,"end_time":30.0}' \
  https://y0h0i3cmzy8m.manus.space/api/video/clip

# 3. 下载剪辑后的视频
curl -O https://y0h0i3cmzy8m.manus.space/api/video/download/clip_xyz789.mp4?type=output
```

## 实际使用案例

### 案例1: 提取视频精彩片段
**需求**: 从20分钟的会议录像中提取5-8分钟的重要讨论部分

**操作**:
1. 上传会议录像文件
2. 设置开始时间: 5分钟 (300秒)
3. 设置结束时间: 8分钟 (480秒)
4. 点击剪辑，获得3分钟的精彩片段

### 案例2: 制作视频预告片
**需求**: 从完整电影中剪辑出30秒预告片

**操作**:
1. 上传电影文件
2. 选择最精彩的30秒片段
3. 一键剪辑，保持原始画质
4. 下载用于社交媒体分享

### 案例3: 批量处理（使用API）
**需求**: 自动化处理多个视频文件

```python
import requests
import os

def process_video(video_path, start_time, end_time):
    # 上传
    with open(video_path, 'rb') as f:
        upload_response = requests.post(
            'https://y0h0i3cmzy8m.manus.space/api/video/upload',
            files={'video': f}
        )
    
    filename = upload_response.json()['file_info']['saved_filename']
    
    # 剪辑
    clip_response = requests.post(
        'https://y0h0i3cmzy8m.manus.space/api/video/clip',
        json={
            'filename': filename,
            'start_time': start_time,
            'end_time': end_time
        }
    )
    
    output_filename = clip_response.json()['output_file']
    
    # 下载
    download_response = requests.get(
        f'https://y0h0i3cmzy8m.manus.space/api/video/download/{output_filename}?type=output'
    )
    
    # 保存
    output_path = f'clipped_{os.path.basename(video_path)}'
    with open(output_path, 'wb') as f:
        f.write(download_response.content)
    
    return output_path

# 批量处理
videos = [
    ('video1.mp4', 10, 60),
    ('video2.mp4', 30, 90),
    ('video3.mp4', 0, 30)
]

for video_path, start, end in videos:
    result = process_video(video_path, start, end)
    print(f'处理完成: {result}')
```

## 常见问题

### Q: 支持哪些视频格式？
A: 支持MP4, AVI, MOV, MKV, WMV, FLV, WebM, M4V等主流格式。

### Q: 剪辑会压缩视频质量吗？
A: 不会！我们使用无损剪辑技术，100%保持原始视频质量。

### Q: 最大支持多大的文件？
A: 目前支持最大500MB的视频文件。

### Q: 剪辑需要多长时间？
A: 由于采用无损剪辑技术，通常只需要几秒钟，与视频长度无关。

### Q: 可以精确到多少秒？
A: 支持0.1秒精度的时间控制。

### Q: 文件会保存多久？
A: 上传的文件会自动清理，建议及时下载剪辑结果。

## 技术优势

- ✅ **无损质量**: 不重新编码，保持100%原始质量
- ✅ **极速处理**: 无需等待，秒级完成剪辑
- ✅ **精确控制**: 0.1秒精度的时间控制
- ✅ **简单易用**: 直观的Web界面和完整的API
- ✅ **安全可靠**: 自动文件管理和错误处理

## 下一步

- 查看完整文档: [README.md](README.md)
- 了解API详情: [API测试结果](API_TEST_RESULTS.md)
- 开始使用: https://y0h0i3cmzy8m.manus.space

---

**开始你的视频剪辑之旅！** 🎬✨

