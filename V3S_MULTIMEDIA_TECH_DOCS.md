# V3S 多媒体播放器 - 技术栈与业务逻辑详解文档

## 目录

1. [项目概述](#1-项目概述)
2. [硬件平台](#2-硬件平台)
3. [软件技术栈](#3-软件技术栈)
4. [系统架构](#4-系统架构)
5. [核心模块业务逻辑](#5-核心模块业务逻辑)
6. [UI设计模式](#6-ui设计模式)
7. [性能优化策略](#7-性能优化策略)
8. [信号槽通信机制](#8-信号槽通信机制)

---

## 1. 项目概述

本项目是一个运行在全志 V3S 嵌入式平台上的多媒体播放器应用，提供音乐播放、视频播放、相机拍照/录像、图片浏览和文件管理等功能。

### 1.1 功能模块

| 模块 | 功能描述 |
|------|----------|
| 音乐播放器 | 支持 MP3/WAV/FLAC/OGG 等格式，带旋转唱片动画和进度条 |
| 视频播放器 | 支持 MP4/AVI/MKV 等格式，Framebuffer 直接输出 |
| 相机 | 拍照和录像功能，实时预览 |
| 图片浏览 | 浏览本地图片，全屏显示 |
| 文件删除 | 分类管理和删除音乐/视频/图片文件 |

---

## 2. 硬件平台

### 2.1 硬件规格

| 组件 | 规格 | 技术说明 |
|------|------|----------|
| **主控芯片** | 全志 V3S (ARM Cortex-A7) | 单核 1.2GHz，低功耗嵌入式处理器 |
| **内存** | 64MB DDR2 | 内存受限，需要严格的内存管理 |
| **显示屏** | 240×320 LCD | 低分辨率竖屏，需要适配 UI |
| **摄像头** | CSI 接口 | sun6i-csi 驱动，支持 800×600 |
| **输入设备** | GPIO 物理按键 | 4 个按键：home/next/prev/enter |

### 2.2 硬件限制与应对策略

```
┌─────────────────────────────────────────────────────────────┐
│                    硬件限制应对策略                          │
├─────────────────┬───────────────────────────────────────────┤
│ 64MB 内存限制   │ • 预览图缩放到 200×150                     │
│                 │ • 录像分辨率限制 320×240                   │
│                 │ • 单缓冲区采集 (BUFFERSIZE=1)              │
│                 │ • 及时释放资源和清理进程                   │
├─────────────────┼───────────────────────────────────────────┤
│ 240×320 低分辨率│ • 纯色替代渐变背景                         │
│                 │ • 简化阴影层数                             │
│                 │ • 边框明暗对比模拟立体感                   │
├─────────────────┼───────────────────────────────────────────┤
│ 4 按键输入      │ • 状态机管理页面导航                       │
│                 │ • 双击检测实现更多操作                     │
│                 │ • 页面历史栈支持返回                       │
└─────────────────┴───────────────────────────────────────────┘
```

---

## 3. 软件技术栈

### 3.1 操作系统层

| 组件 | 版本/说明 |
|------|-----------|
| Linux 内核 | 5.4.31 (嵌入式定制) |
| 根文件系统 | Buildroot / Yocto 构建 |
| 显示驱动 | Framebuffer (/dev/fb0) |
| 输入驱动 | Linux Input 子系统 (/dev/input/event0) |
| 摄像头驱动 | sun6i-csi (V4L2 接口) |
| 音频驱动 | ALSA |

### 3.2 应用框架层

| 技术 | 用途 | 说明 |
|------|------|------|
| **Python 3.x** | 主开发语言 | 快速开发，跨平台 |
| **PyQt5** | GUI 框架 | 丰富的控件和动画支持 |
| **OpenCV (cv2)** | 图像处理 | 摄像头采集、图像保存 |
| **NumPy** | 数值计算 | 图像数据处理 |

### 3.3 多媒体处理工具

| 工具 | 功能 | 使用方式 |
|------|------|----------|
| **FFmpeg** | 音频解码 | 管道输出 PCM 到 aplay |
| **FFprobe** | 媒体信息获取 | 获取音频时长 |
| **aplay** | 音频播放 | ALSA 播放器 |
| **MPlayer** | 视频播放 | Framebuffer 输出，Slave 模式控制 |

### 3.4 技术栈架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      应用层 (Python)                         │
├─────────────────────────────────────────────────────────────┤
│  main.py │ PageManager │ Music_page │ Video_page │ Camera  │
├─────────────────────────────────────────────────────────────┤
│                      GUI 框架 (PyQt5)                        │
│  QWidget │ QPainter │ QPropertyAnimation │ pyqtSignal      │
├─────────────────────────────────────────────────────────────┤
│                    多媒体处理层                              │
│  FFmpeg │ MPlayer │ OpenCV │ ALSA (aplay)                  │
├─────────────────────────────────────────────────────────────┤
│                    Linux 驱动层                              │
│  Framebuffer │ V4L2 │ Input 子系统 │ ALSA                  │
├─────────────────────────────────────────────────────────────┤
│                    硬件层 (V3S)                              │
│  LCD │ CSI Camera │ GPIO Keys │ Audio Codec                │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. 系统架构

### 4.1 项目目录结构

```
src/
├── main.py              # 程序入口，主窗口初始化
├── PageManager.py       # 页面管理器，3D轮播效果，页面切换
├── key_scan.py          # 物理按键扫描模块
├── page/                # 功能页面模块
│   ├── Music_page.py    # 音乐列表页面
│   ├── MusicPlayer_page.py  # 音乐播放详情页面
│   ├── Video_page.py    # 视频播放页面
│   ├── Camera_page.py   # 相机拍照/录像页面
│   ├── Picture_page.py  # 图片浏览页面
│   └── Delete_page.py   # 文件删除页面
└── ui/                  # UI 定义文件
    ├── *.ui             # Qt Designer XML 文件
    └── Ui_*.py          # pyuic5 生成的 Python 代码
```

### 4.2 页面层级结构

```
┌─────────────────────────────────────────────────────────────┐
│                    一级页面 (3D 轮播)                        │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                   │
│  │音乐 │ │视频 │ │相机 │ │图片 │ │删除 │                   │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                   │
├─────┼──────┼──────┼──────┼──────┼───────────────────────────┤
│     ▼      ▼      ▼      ▼      ▼                          │
│  ┌─────┐┌─────┐┌─────┐┌─────┐┌─────┐                       │
│  │音乐 ││视频 ││相机 ││图片 ││删除 │  二级页面              │
│  │列表 ││列表 ││预览 ││列表 ││分类 │                       │
│  └──┬──┘└─────┘└─────┘└─────┘└──┬──┘                       │
│     ▼                           ▼                          │
│  ┌─────┐                     ┌─────┐                       │
│  │播放 │                     │文件 │  三级页面              │
│  │详情 │                     │列表 │                       │
│  └─────┘                     └─────┘                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. 核心模块业务逻辑

### 5.1 主程序入口 (main.py)

#### 5.1.1 功能职责
- 创建 QApplication 实例
- 初始化主窗口 (240×320 全屏无边框)
- 注册进程清理函数
- 处理系统信号 (SIGTERM/SIGINT)

#### 5.1.2 核心代码逻辑

```python
# 进程清理函数 - 确保退出时清理残留进程
def cleanup_processes():
    os.system("killall -9 ffmpeg 2>/dev/null")
    os.system("killall -9 aplay 2>/dev/null")
    os.system("killall -9 mplayer 2>/dev/null")

# 信号处理 - 优雅退出
signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

# 退出时自动清理
atexit.register(cleanup_processes)
```

#### 5.1.3 主窗口初始化流程

```
┌──────────────────┐
│ QApplication     │
└────────┬─────────┘
         ▼
┌──────────────────┐
│ MainWindow       │
│ • 设置 240×320   │
│ • 无边框全屏     │
│ • 渐变背景       │
└────────┬─────────┘
         ▼
┌──────────────────┐
│ PageManager      │
│ • 创建轮播       │
│ • 启动按键监控   │
└──────────────────┘
```

### 5.2 页面管理器 (PageManager.py)

#### 5.2.1 功能职责
- 管理一级页面 3D 轮播效果
- 处理页面切换动画
- 维护页面历史栈
- 分发按键事件

#### 5.2.2 3D 轮播卡片系统

**PrimaryPageCard 类 - 自定义绘制卡片**

```python
class PrimaryPageCard(QWidget):
    # 使用 pyqtProperty 实现可动画属性
    scale = pyqtProperty(float, get_scale, set_scale)
    card_opacity = pyqtProperty(float, get_opacity, set_opacity)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 1. 绘制多层阴影增强立体感
        painter.setBrush(QColor(0, 0, 0, 50))
        painter.drawRoundedRect(x + 6, y + 6, w, h, radius, radius)
        
        # 2. 绘制卡片主体
        painter.setBrush(base_color)
        painter.drawRoundedRect(x, y, w, h, radius, radius)
        
        # 3. 绘制图标 (音符/播放/相机等)
        self._draw_icon(painter, icon_cx, icon_cy, icon_size)
        
        # 4. 绘制标题和描述
        painter.drawText(title_rect, Qt.AlignCenter, self.title)
```

**Carousel3D 类 - 3D 轮播控制**

```python
class Carousel3D(QWidget):
    def _update_card_positions(self, animated=False):
        for i, card in enumerate(self.cards):
            diff = i - self.current_index
            
            if diff == 0:
                # 当前卡片：居中、最大、完全不透明
                target_scale, target_opacity = 1.0, 1.0
            elif abs(diff) == 1:
                # 相邻卡片：偏移、缩小、半透明
                target_scale, target_opacity = 0.78, 0.55
            else:
                # 远处卡片：隐藏
                target_scale, target_opacity = 0.6, 0.0
            
            if animated:
                self._animate_card(card, target_x, target_y, target_scale, target_opacity)
```

**卡片动画实现**

```python
def _animate_card(self, card, target_x, target_y, target_scale, target_opacity):
    # 位置动画
    pos_anim = QPropertyAnimation(card, b"pos")
    pos_anim.setDuration(280)
    pos_anim.setEasingCurve(QEasingCurve.OutCubic)
    
    # 缩放动画
    scale_anim = QPropertyAnimation(card, b"scale")
    
    # 透明度动画
    opacity_anim = QPropertyAnimation(card, b"card_opacity")
    
    # 同时启动所有动画
    pos_anim.start()
    scale_anim.start()
    opacity_anim.start()
```

#### 5.2.3 页面切换动画

```
进入二级页面动画流程：
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ 一级页面    │ -> │ 一级淡出    │ -> │ 二级滑入    │
│ (轮播显示)  │    │ (opacity)   │    │ (position)  │
└─────────────┘    └─────────────┘    └─────────────┘

返回一级页面动画流程：
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ 二级页面    │ -> │ 二级滑出    │ -> │ 一级淡入    │
│ (当前显示)  │    │ (position)  │    │ (opacity)   │
└─────────────┘    └─────────────┘    └─────────────┘
```

#### 5.2.4 页面历史栈管理

```python
class PageManager:
    def __init__(self):
        self.page_history = []  # 页面历史栈
        
    def _switch_secondary_page(self, page_name):
        # 保存当前页面到历史栈
        if self.current_secondary_page:
            self.page_history.append(self.current_secondary_page)
        self.current_secondary_page = page_name
        
    def _back_to_previous_page(self):
        if self.page_history:
            # 从历史栈弹出上一个页面
            prev_page = self.page_history.pop()
            self._show_page(prev_page)
        else:
            # 历史栈为空，返回一级页面
            self._back_to_primary()
```

#### 5.2.5 按键事件处理

```python
def _handle_primary_key(self, key):
    """一级页面按键处理"""
    if key == "next":
        self.primary_carousel.next_card()
    elif key == "prev":
        self.primary_carousel.prev_card()
    elif key == "enter":
        self._enter_secondary_page(self.primary_carousel.current_index)
    elif key == "home":
        # 返回第一个功能
        self.primary_carousel.current_index = 0

def _handle_secondary_key(self, key):
    """二级页面按键处理"""
    if key == "home":
        # 双击检测
        if current_time - self.last_home_press < 0.5:
            self._back_to_home()  # 双击返回主页
        else:
            self._back_to_previous_page()  # 单击返回上一页
    else:
        # 传递给当前页面处理
        current_page.handle_key(key)
```

---

### 5.3 按键输入系统 (key_scan.py)

#### 5.3.1 功能职责
- 读取 Linux Input 子系统事件
- 解析按键码并映射为功能键
- 非阻塞轮询，不影响 UI 响应

#### 5.3.2 Linux Input 事件读取

```python
class KeyMonitor:
    def __init__(self, device="/dev/input/event0"):
        # 按键映射表
        self.key_map = {
            115: "home",    # 返回键
            114: "next",    # 前进键
            0x161: "prev",  # 上一个
            0x160: "enter"  # 确认键
        }
        
        # 非阻塞打开设备
        self.fd = os.open(device, os.O_RDONLY | os.O_NONBLOCK)
        
        # QTimer 轮询
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_keys)
        self.timer.start(50)  # 每 50ms 检查一次
```

#### 5.3.3 事件解析

```python
def check_keys(self):
    # Linux input_event 结构
    # struct input_event {
    #     struct timeval time;  // long, long
    #     __u16 type;           // unsigned short
    #     __u16 code;           // unsigned short
    #     __s32 value;          // unsigned int
    # };
    
    event_format = 'llHHI'
    event_size = struct.calcsize(event_format)
    
    # 检查是否有数据可读
    r, _, _ = select.select([self.fd], [], [], 0)
    if not r:
        return
    
    data = os.read(self.fd, event_size)
    (tv_sec, tv_usec, evtype, code, value) = struct.unpack(event_format, data)
    
    # 只处理按键按下事件 (EV_KEY=1, value=1)
    if evtype == 0x01 and value == 1:
        key_name = self.key_map.get(code, f"key_{code}")
        self.callback(key_name)
```

#### 5.3.4 按键事件流程

```
┌─────────────────┐
│ GPIO 按键按下   │
└────────┬────────┘
         ▼
┌─────────────────┐
│ Linux Input     │
│ /dev/input/event0
└────────┬────────┘
         ▼
┌─────────────────┐
│ KeyMonitor      │
│ • 读取事件      │
│ • 解析按键码    │
│ • 映射功能键    │
└────────┬────────┘
         ▼
┌─────────────────┐
│ PageManager     │
│ • 分发到页面    │
│ • 执行操作      │
└─────────────────┘
```

### 5.4 音乐播放系统 (Music_page.py, MusicPlayer_page.py)

#### 5.4.1 功能职责
- 扫描和显示音乐文件列表
- 使用 FFmpeg + aplay 播放音频
- 支持暂停/继续/上一首/下一首
- 显示播放进度和旋转唱片动画

#### 5.4.2 音频播放管道

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ 音频文件    │ -> │ FFmpeg      │ -> │ 管道       │ -> │ aplay       │
│ .mp3/.wav   │    │ 解码为 PCM  │    │ stdout     │    │ ALSA 播放   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

**播放命令构建**

```python
def music_play(self):
    music_path = os.path.join(self.file_path, self.music_names[self.music_index])
    
    # FFmpeg 解码为 16bit 44.1kHz 立体声 PCM，管道输出到 aplay
    command = f'''ffmpeg -i "{music_path}" \
        -f s16le \
        -acodec pcm_s16le \
        -ar 44100 \
        -ac 2 \
        - 2>/dev/null | aplay -f S16_LE -r 44100 -c 2 -q'''
    
    self.process = subprocess.Popen(
        command,
        shell=True,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        preexec_fn=os.setsid  # 创建新进程组，便于统一管理
    )
```

#### 5.4.3 播放控制 (暂停/继续/停止)

```python
def music_pause(self):
    """暂停播放 - 发送 SIGSTOP 信号"""
    if self.process and self.is_playing:
        pgid = os.getpgid(self.process.pid)
        os.killpg(pgid, signal.SIGSTOP)
        self.is_paused = True

def music_resume(self):
    """继续播放 - 发送 SIGCONT 信号"""
    if self.process and self.is_paused:
        pgid = os.getpgid(self.process.pid)
        os.killpg(pgid, signal.SIGCONT)
        self.is_paused = False

def music_stop(self):
    """停止播放"""
    if self.process:
        # 1. 如果暂停中，先恢复
        if self.is_paused:
            os.killpg(os.getpgid(self.process.pid), signal.SIGCONT)
        
        # 2. 发送 SIGTERM 请求终止
        os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
        
        # 3. 等待进程结束，超时则强制 SIGKILL
        try:
            self.process.wait(timeout=0.5)
        except:
            os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
        
        # 4. 清理可能残留的 aplay 进程
        os.system("killall -9 aplay 2>/dev/null")
```

#### 5.4.4 播放进度管理

```python
def _get_audio_duration(self, file_path):
    """使用 ffprobe 获取音频时长"""
    cmd = f'ffprobe -v error -show_entries format=duration \
            -of default=noprint_wrappers=1:nokey=1 "{file_path}"'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        return int(float(result.stdout.strip()))
    return 0

def _update_progress(self):
    """更新进度条 (每 500ms 调用)"""
    if self.is_playing and not self.is_paused:
        self.current_time = self.paused_time + (time.time() - self.play_start_time)
        
        # 更新时间显示
        self.current_time_label.setText(self._format_time(self.current_time))
        
        # 更新进度条
        if self.total_duration > 0:
            progress = min(100, int(self.current_time / self.total_duration * 100))
            self.progress_bar.setValue(progress)
```

#### 5.4.5 播放器动画组件

**旋转唱片 (RotatingDisc)**

```python
class RotatingDisc(QWidget):
    def __init__(self):
        self._rotation = 0.0
        self.rotation_timer = QTimer()
        self.rotation_timer.timeout.connect(self._update_rotation)
    
    def start_rotation(self):
        self.rotation_timer.start(50)  # 20fps
    
    def _update_rotation(self):
        self._rotation = (self._rotation + 2) % 360  # 每帧旋转 2 度
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.translate(cx, cy)
        painter.rotate(self._rotation)  # 应用旋转
        painter.translate(-cx, -cy)
        
        # 绘制唱片外圈、纹路、标签、中心孔
        painter.drawEllipse(...)
```

**音乐频谱 (MusicBars)**

```python
class MusicBars(QWidget):
    def _update_bars(self):
        import random
        # 生成随机目标高度
        self._target_heights = [random.uniform(0.3, 1.0) for _ in range(5)]
        # 平滑过渡
        for i in range(5):
            self._bar_heights[i] += (self._target_heights[i] - self._bar_heights[i]) * 0.3
        self.update()
```

#### 5.4.6 自动播放下一首

```python
def _check_process(self):
    """检查播放进程状态 (每秒调用)"""
    if self.process and self.is_playing and not self.is_paused:
        ret = self.process.poll()
        if ret is not None:
            # 播放结束，自动下一首
            self.process = None
            self.is_playing = False
            self._play_next()

def _play_next(self):
    """播放下一首"""
    self.music_index = (self.music_index + 1) % len(self.music_names)
    self._update_song_display()
    self.song_changed.emit(self.music_index)  # 通知列表页面同步
    QTimer.singleShot(300, self.start_play)
```

---

### 5.5 视频播放系统 (Video_page.py)

#### 5.5.1 功能职责
- 扫描和显示视频文件列表
- 使用 MPlayer Framebuffer 输出播放视频
- 支持暂停/继续/停止

#### 5.5.2 MPlayer Framebuffer 播放

```python
def video_start(self):
    video_path = self.file_path + self.video_names[self.video_index]
    
    command = [
        "mplayer",
        "-vo", "fbdev2",        # Framebuffer 视频输出
        "-vf", "scale=240:320", # 缩放到屏幕尺寸
        "-framedrop",           # 丢帧保持音视频同步
        "-fixed-vo",            # 固定视频输出
        "-nocache",             # 禁用缓存，减少内存占用
        "-noborder",            # 无边框
        "-fs",                  # 全屏
        "-quiet",               # 安静模式
        "-slave",               # Slave 模式，接受命令控制
        "-speed", "1.0",        # 正常速度
        video_path
    ]
    
    self.process = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,   # 用于发送控制命令
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
```

#### 5.5.3 Slave 模式控制

```python
def video_pause(self):
    """暂停/继续播放"""
    if self.process:
        # 发送 pause 命令到 MPlayer
        self.process.stdin.write(b'pause\n')
        self.process.stdin.flush()
        self.is_paused = not self.is_paused

def video_stop(self):
    """停止播放"""
    if self.process:
        # 发送 quit 命令
        self.process.stdin.write(b'quit\n')
        self.process.stdin.flush()
        self.process.wait(timeout=0.5)
```

#### 5.5.4 双击检测

```python
def handle_key(self, key):
    if key == "enter":
        self.enter_click_count += 1
        
        if self.enter_click_count == 1:
            # 第一次点击，启动定时器等待双击
            self.click_timer.start(400)  # 400ms 超时
        elif self.enter_click_count >= 2:
            # 双击检测到，停止播放
            self.click_timer.stop()
            self.enter_click_count = 0
            self.video_stop()

def _handle_single_click(self):
    """单击处理 (定时器超时调用)"""
    if self.enter_click_count == 1:
        if self.process:
            self.video_pause()  # 单击暂停/继续
        else:
            self.video_start()  # 单击开始播放
    self.enter_click_count = 0
```

### 5.6 相机系统 (Camera_page.py)

#### 5.6.1 功能职责
- 使用 OpenCV + V4L2 采集摄像头画面
- 实时预览 (200×150 缩放)
- 拍照保存 JPEG 图片
- 录像保存 AVI 视频

#### 5.6.2 V4L2 摄像头初始化

```python
def start_camera(self):
    # 使用 V4L2 后端打开摄像头
    self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
    
    # 尝试使用 MJPEG 格式 (压缩格式，帧率更高)
    self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))
    
    # CSI 驱动只支持 800×600
    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 800)
    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)
    
    # 单缓冲区，减少延迟
    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    # 启动采集线程
    self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
    self.capture_thread.start()
```

#### 5.6.3 多线程采集架构

```
┌─────────────────────────────────────────────────────────────┐
│                      主线程 (PyQt5)                          │
│  • UI 更新                                                   │
│  • 按键处理                                                  │
│  • 信号槽通信                                                │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │ _update_frame.emit(rgb)
                              │ (线程安全信号)
┌─────────────────────────────────────────────────────────────┐
│                      采集线程                                │
│  • 读取摄像头帧                                              │
│  • 图像翻转处理                                              │
│  • 预览缩放                                                  │
│  • 录像写入                                                  │
└─────────────────────────────────────────────────────────────┘
```

**采集线程实现**

```python
def _capture_loop(self):
    """采集线程主循环"""
    last_preview_time = 0
    preview_interval = 0.1  # 100ms 预览间隔 (10fps)
    
    while not self.stop_capture and self.cap and self.camera_ok:
        ret, frame = self.cap.read()
        if not ret or frame is None:
            time.sleep(0.02)
            continue
        
        current_time = time.time()
        
        # 图像翻转 (根据摄像头安装方向)
        frame = cv2.flip(frame, -1)
        
        # 保存当前帧用于拍照
        self.current_frame = frame.copy()
        
        # 录像写入 (使用锁保护)
        with self.writer_lock:
            if self.is_recording and self.video_writer is not None:
                small_rec = cv2.resize(frame, (320, 240))
                self.video_writer.write(small_rec)
                self.frame_count += 1
        
        # 预览更新 (限制帧率)
        if current_time - last_preview_time >= preview_interval:
            small = cv2.resize(frame, (self.preview_w, self.preview_h))
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            self._update_frame.emit(rgb.copy())  # 信号发送到主线程
            last_preview_time = current_time
```

**主线程预览更新**

```python
def _on_frame_update(self, rgb):
    """更新预览 (主线程槽函数)"""
    h, w = rgb.shape[:2]
    qimg = QImage(rgb.data, w, h, w * 3, QImage.Format_RGB888)
    self.ui.label.setPixmap(QPixmap.fromImage(qimg))
```

#### 5.6.4 拍照功能

```python
def take_photo(self):
    if self.is_recording:
        self._notify.emit("录像中")
        return
    
    if not self.camera_ok or self.current_frame is None:
        self._notify.emit("相机未就绪")
        return
    
    frame = self.current_frame.copy()
    path = os.path.join(self.photo_path, f"photo_{time.strftime('%Y%m%d_%H%M%S')}.jpg")
    
    self._notify.emit("保存中...")
    
    def save():
        # 保存 JPEG，质量 85%
        ok = cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        
        # 强制同步文件系统 (嵌入式设备重要)
        try:
            os.sync()
        except:
            pass
        
        if ok and os.path.exists(path) and os.path.getsize(path) > 0:
            self._notify.emit("已保存")
            self.photo_taken.emit(path)
        else:
            self._notify.emit("保存失败")
    
    # 异步保存，不阻塞 UI
    threading.Thread(target=save, daemon=True).start()
```

#### 5.6.5 录像功能

```python
def _start_recording(self):
    """开始录像"""
    self.recording_file = os.path.join(
        self.video_path, 
        f"video_{time.strftime('%Y%m%d_%H%M%S')}.avi"
    )
    
    with self.writer_lock:
        # XVID 编码，6fps，320×240 分辨率
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        self.video_writer = cv2.VideoWriter(
            self.recording_file, 
            fourcc, 
            self.target_fps,  # 6fps
            (320, 240)
        )
        
        self.is_recording = True
        self.frame_count = 0
        self.record_start_time = time.time()

def _stop_recording_now(self):
    """停止录像"""
    self.is_recording = False
    
    # 使用锁安全获取并清空 writer
    with self.writer_lock:
        writer = self.video_writer
        self.video_writer = None
    
    if writer is None:
        return
    
    self.saving = True
    self._notify.emit("保存中...")
    
    def finish():
        duration = time.time() - self.record_start_time
        actual_fps = self.frame_count / duration if duration > 0 else 0
        
        writer.release()
        time.sleep(0.3)  # 等待文件系统同步
        
        if os.path.exists(self.recording_file) and os.path.getsize(self.recording_file) > 1000:
            self._notify.emit("已保存")
        else:
            self._notify.emit("保存失败")
        
        self.saving = False
    
    threading.Thread(target=finish, daemon=True).start()
```

---

### 5.7 图片浏览系统 (Picture_page.py)

#### 5.7.1 功能职责
- 扫描和显示图片文件列表
- 使用 FFmpeg 全屏显示图片到 Framebuffer

#### 5.7.2 FFmpeg Framebuffer 显示

```python
def picture_show(self):
    picture_path = self.file_path + self.picture_names[self.picture_index]
    
    command = [
        'ffmpeg',
        '-i', picture_path,
        '-vf', 'scale=240:320',    # 缩放到屏幕尺寸
        '-pix_fmt', 'rgb565le',    # 16 位色深 (Framebuffer 格式)
        '-f', 'fbdev',             # Framebuffer 设备输出
        '/dev/fb0'
    ]
    
    self.process = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
```

#### 5.7.3 图片切换逻辑

```python
def handle_key(self, key):
    if key == "prev":
        if self.process:
            self.picture_close()  # 关闭当前图片
            self.picture_index = (self.picture_index - 1) % len(self.picture_names)
            self.picture_show()   # 显示上一张
        else:
            # 只切换选择，不显示
            self.picture_index = (self.picture_index - 1) % len(self.picture_names)
            self.ui.listWidget.setCurrentRow(self.picture_index)
```

---

### 5.8 文件删除系统 (Delete_page.py)

#### 5.8.1 功能职责
- 分类显示音乐/视频/图片文件
- 两级状态机管理界面
- 删除选中的文件

#### 5.8.2 两级状态机

```
┌─────────────────────────────────────────────────────────────┐
│                    状态: type_list                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 🎵 音乐文件                                          │   │
│  │ 🎬 视频文件                                          │   │
│  │ 🖼️ 图片文件                                          │   │
│  └─────────────────────────────────────────────────────┘   │
│  按键: prev/next 切换分类, enter 进入文件列表              │
└─────────────────────────────────────────────────────────────┘
                              │ enter
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    状态: file_list                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ song1.mp3                                            │   │
│  │ song2.wav                                            │   │
│  │ song3.flac                                           │   │
│  └─────────────────────────────────────────────────────┘   │
│  按键: prev/next 切换文件, enter 删除, home 返回分类       │
└─────────────────────────────────────────────────────────────┘
```

#### 5.8.3 文件扫描

```python
def _show_file_list(self):
    ft = self.file_types[self.current_type_index]
    self.current_files = []
    
    # 扫描指定目录下的文件
    if os.path.exists(ft["path"]):
        for f in os.listdir(ft["path"]):
            ext = os.path.splitext(f)[1].lower()
            if ext in ft["ext"]:
                self.current_files.append(f)
    
    self.current_files.sort()
```

#### 5.8.4 文件删除

```python
def _delete_current_file(self):
    ft = self.file_types[self.current_type_index]
    filename = self.current_files[self.current_file_index]
    filepath = os.path.join(ft["path"], filename)
    
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            self._show_message("✓ 已删除", True)
            
            # 更新列表
            self.current_files.pop(self.current_file_index)
            self.file_list.takeItem(self.current_file_index)
            
            # 调整索引
            if self.current_file_index >= len(self.current_files):
                self.current_file_index = len(self.current_files) - 1
    except Exception as e:
        self._show_message("删除失败", False)
```

#### 5.8.5 Home 键特殊处理

```python
def handle_home_key(self):
    """处理 home 键，返回 True 表示已处理"""
    if self.current_state == 'file_list':
        # 在文件列表按 home 返回分类列表
        self._show_type_list()
        return True  # 已处理，不传递给 PageManager
    else:
        # 在分类列表，不处理，让 PageManager 处理
        return False
```

---

## 6. UI 设计模式

### 6.1 Qt Designer + pyuic5 工作流

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Qt Designer     │ -> │ .ui 文件        │ -> │ Ui_*.py         │
│ 可视化设计      │    │ XML 格式        │    │ Python 代码     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                      │
                                                      ▼
                                              ┌─────────────────┐
                                              │ *_page.py       │
                                              │ 继承 QWidget    │
                                              │ 调用 setupUi()  │
                                              └─────────────────┘
```

### 6.2 现代化样式设计

**渐变背景**

```python
background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
    stop:0 #1a1a2e,    # 顶部深色
    stop:0.5 #16213e,  # 中间色
    stop:1 #0f3460);   # 底部深色
```

**圆角卡片**

```python
background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
    stop:0 #4facfe, stop:1 #00f2fe);  # 蓝色渐变
border-radius: 15px;                   # 圆角
border: none;
```

**半透明效果**

```python
background: rgba(255, 255, 255, 0.1);  # 10% 白色
border: 1px solid rgba(255, 255, 255, 0.2);
```

**列表项样式**

```python
QListWidget::item {
    padding: 8px 6px;
    color: rgba(255,255,255,0.8);
    border-radius: 5px;
}
QListWidget::item:selected {
    background: qlineargradient(...);
    color: white;
    font-weight: bold;
}
QListWidget::item:hover {
    background: rgba(79, 172, 254, 0.2);
}
```

### 6.3 自定义绘图 (QPainter)

**卡片绘制流程**

```python
def paintEvent(self, event):
    painter = QPainter(self)
    painter.setRenderHint(QPainter.Antialiasing)  # 抗锯齿
    
    # 1. 绘制阴影层
    painter.setBrush(QColor(0, 0, 0, 50))
    painter.drawRoundedRect(x + 6, y + 6, w, h, radius, radius)
    
    # 2. 绘制底色 (稍暗)
    painter.setBrush(base_color.darker(130))
    painter.drawRoundedRect(x, y, w, h, radius, radius)
    
    # 3. 绘制主面板
    painter.setBrush(base_color)
    painter.drawRoundedRect(x + 2, y + 2, w - 4, h - 5, radius - 2, radius - 2)
    
    # 4. 绘制高亮边框
    painter.setPen(QPen(QColor(255, 255, 255, 70), 1.5))
    painter.drawRoundedRect(x + 3, y + 3, w - 6, h - 8, radius - 3, radius - 3)
    
    # 5. 绘制图标
    self._draw_icon(painter, icon_cx, icon_cy, icon_size)
    
    # 6. 绘制文字
    painter.drawText(title_rect, Qt.AlignCenter, self.title)
```

**图标绘制示例 (音符)**

```python
def _draw_icon(self, painter, cx, cy, size):
    painter.setPen(QPen(QColor(255, 255, 255), 2.5))
    painter.setBrush(QColor(255, 255, 255))
    
    if self.icon_type == 'music':
        # 音符头
        head_w, head_h = size * 0.32, size * 0.22
        painter.drawEllipse(int(cx - head_w/2), int(cy + size*0.12), int(head_w), int(head_h))
        
        # 音符杆
        painter.drawLine(int(cx + head_w/2 - 1), int(cy + size*0.22), 
                        int(cx + head_w/2 - 1), int(cy - size*0.22))
        
        # 旗帜 (贝塞尔曲线)
        path = QPainterPath()
        path.moveTo(cx + head_w/2 - 1, cy - size*0.22)
        path.quadTo(cx + size*0.25, cy - size*0.1, cx + head_w/2 - 1, cy + size*0.02)
        painter.drawPath(path)
```

---

## 7. 性能优化策略

### 7.1 内存优化

| 优化项 | 方法 | 效果 |
|--------|------|------|
| 预览图缩放 | 800×600 → 200×150 | 减少 94% 内存 |
| 录像分辨率 | 320×240 | 适合低内存设备 |
| 单缓冲区 | BUFFERSIZE=1 | 减少延迟和内存 |
| 进程清理 | killall 残留进程 | 防止内存泄漏 |
| 资源释放 | atexit 注册清理 | 确保退出时释放 |

### 7.2 CPU 优化

| 优化项 | 方法 | 效果 |
|--------|------|------|
| 预览帧率 | 限制 10fps | 减少 CPU 占用 |
| 录像帧率 | 6fps | 平衡质量和性能 |
| 非阻塞 IO | O_NONBLOCK | 不阻塞主线程 |
| 定时器轮询 | 50ms 间隔 | 平衡响应和 CPU |

### 7.3 UI 优化

| 优化项 | 方法 | 效果 |
|--------|------|------|
| 纯色背景 | 替代复杂渐变 | 减少渲染开销 |
| 简化阴影 | 2-3 层阴影 | 保持效果减少计算 |
| 动画时长 | 200-300ms | 流畅且不卡顿 |
| 缓动曲线 | OutCubic | 自然的动画效果 |

---

## 8. 信号槽通信机制

### 8.1 页面间通信

```python
# 定义信号
class MusicPage(QWidget):
    main_page = pyqtSignal()           # 返回主页
    enter_player_page = pyqtSignal()   # 进入播放器

class MusicPlayerPage(QWidget):
    back_to_list = pyqtSignal()        # 返回列表
    song_changed = pyqtSignal(int)     # 歌曲切换

# 连接信号
self.music_page.main_page.connect(self._back_to_primary)
self.music_page.enter_player_page.connect(self._enter_music_player)
self.music_player_page.song_changed.connect(self._sync_music_index)
```

### 8.2 线程安全通信

```python
class CameraPage(QWidget):
    # 定义线程安全信号
    _notify = pyqtSignal(str)          # 消息通知
    _update_frame = pyqtSignal(object) # 帧更新
    
    def __init__(self):
        # 连接信号到槽函数 (主线程执行)
        self._notify.connect(self._show_msg)
        self._update_frame.connect(self._on_frame_update)
    
    def _capture_loop(self):
        """采集线程"""
        # 通过信号发送数据到主线程
        self._update_frame.emit(rgb.copy())
    
    def _on_frame_update(self, rgb):
        """主线程槽函数"""
        # 安全更新 UI
        self.ui.label.setPixmap(QPixmap.fromImage(qimg))
```

### 8.3 信号流程图

```
┌─────────────────────────────────────────────────────────────┐
│                      信号流程                                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  MusicPage                    PageManager                   │
│  ┌─────────┐                  ┌─────────┐                   │
│  │ enter_  │ ──────────────> │ _enter_ │                   │
│  │ player_ │                  │ music_  │                   │
│  │ page    │                  │ player  │                   │
│  └─────────┘                  └────┬────┘                   │
│                                    │                        │
│                                    ▼                        │
│  MusicPlayerPage              ┌─────────┐                   │
│  ┌─────────┐                  │ set_    │                   │
│  │ song_   │ <────────────── │ music_  │                   │
│  │ changed │                  │ data    │                   │
│  └────┬────┘                  └─────────┘                   │
│       │                                                     │
│       ▼                                                     │
│  ┌─────────┐                  ┌─────────┐                   │
│  │ _sync_  │ ──────────────> │ update  │                   │
│  │ music_  │                  │ list    │                   │
│  │ index   │                  │ widget  │                   │
│  └─────────┘                  └─────────┘                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 附录：依赖库清单

### Python 包

```
PyQt5>=5.15      # GUI 框架
opencv-python    # 图像处理 (cv2)
numpy            # 数值计算
```

### 系统工具

```
ffmpeg           # 音频解码、图片显示
ffprobe          # 媒体信息获取
aplay            # ALSA 音频播放器
mplayer          # 视频播放器
v4l2-ctl         # 摄像头配置工具
```

### 开发工具

```
Qt Designer      # UI 可视化设计
pyuic5           # UI 文件转 Python
v4l2-ctl         # 摄像头调试
adb/ssh          # 设备调试连接
```

---

*文档生成时间: 2025年12月27日*