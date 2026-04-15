# MusicPlayer_page.py - 音乐播放详情页面（带动画和进度条）
import os
import sys
import subprocess
import signal
import time
import math
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, QProgressBar
from PyQt5.QtCore import pyqtSignal, Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QLinearGradient, QPainterPath


class RotatingDisc(QWidget):
    """旋转唱片动画组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 120)
        self._rotation = 0.0
        self._is_playing = False
        
        # 旋转动画定时器
        self.rotation_timer = QTimer()
        self.rotation_timer.timeout.connect(self._update_rotation)
        
    def get_rotation(self):
        return self._rotation
    
    def set_rotation(self, value):
        self._rotation = value % 360
        self.update()
    
    rotation = pyqtProperty(float, get_rotation, set_rotation)
    
    def start_rotation(self):
        self._is_playing = True
        self.rotation_timer.start(50)  # 20fps
    
    def stop_rotation(self):
        self._is_playing = False
        self.rotation_timer.stop()
    
    def _update_rotation(self):
        self._rotation = (self._rotation + 2) % 360  # 每帧旋转2度
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        cx, cy = self.width() // 2, self.height() // 2
        
        # 保存状态并旋转
        painter.translate(cx, cy)
        painter.rotate(self._rotation)
        painter.translate(-cx, -cy)
        
        # 外圈阴影
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 60))
        painter.drawEllipse(cx - 54, cy - 54 + 3, 108, 108)
        
        # 唱片外圈 - 渐变
        gradient = QLinearGradient(cx - 55, cy - 55, cx + 55, cy + 55)
        gradient.setColorAt(0, QColor("#2d2d2d"))
        gradient.setColorAt(0.5, QColor("#1a1a1a"))
        gradient.setColorAt(1, QColor("#2d2d2d"))
        painter.setBrush(gradient)
        painter.drawEllipse(cx - 55, cy - 55, 110, 110)
        
        # 唱片纹路
        painter.setPen(QPen(QColor(60, 60, 60), 1))
        for r in range(20, 50, 6):
            painter.drawEllipse(cx - r, cy - r, r * 2, r * 2)
        
        # 唱片标签（中心彩色圆）
        label_gradient = QLinearGradient(cx - 20, cy - 20, cx + 20, cy + 20)
        label_gradient.setColorAt(0, QColor("#4facfe"))
        label_gradient.setColorAt(1, QColor("#00f2fe"))
        painter.setPen(Qt.NoPen)
        painter.setBrush(label_gradient)
        painter.drawEllipse(cx - 22, cy - 22, 44, 44)
        
        # 中心小孔
        painter.setBrush(QColor("#1a1a2e"))
        painter.drawEllipse(cx - 5, cy - 5, 10, 10)
        
        # 高光
        painter.setBrush(QColor(255, 255, 255, 30))
        painter.drawEllipse(cx - 45, cy - 50, 40, 20)


class MusicBars(QWidget):
    """音乐频谱动画组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(80, 40)
        self._is_playing = False
        self._bar_heights = [0.3, 0.5, 0.7, 0.4, 0.6]
        self._target_heights = [0.3, 0.5, 0.7, 0.4, 0.6]
        
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self._update_bars)
    
    def start_animation(self):
        self._is_playing = True
        self.animation_timer.start(100)
    
    def stop_animation(self):
        self._is_playing = False
        self.animation_timer.stop()
        self._bar_heights = [0.2, 0.2, 0.2, 0.2, 0.2]
        self.update()
    
    def _update_bars(self):
        import random
        # 生成新的目标高度
        self._target_heights = [random.uniform(0.3, 1.0) for _ in range(5)]
        # 平滑过渡
        for i in range(5):
            self._bar_heights[i] += (self._target_heights[i] - self._bar_heights[i]) * 0.3
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        bar_width = 10
        gap = 4
        max_height = 35
        start_x = (self.width() - (bar_width * 5 + gap * 4)) // 2
        
        colors = ["#4facfe", "#00f2fe", "#43e97b", "#00f2fe", "#4facfe"]
        
        for i, height_ratio in enumerate(self._bar_heights):
            x = start_x + i * (bar_width + gap)
            bar_height = int(max_height * height_ratio)
            y = self.height() - bar_height - 2
            
            # 渐变色条
            gradient = QLinearGradient(x, y + bar_height, x, y)
            gradient.setColorAt(0, QColor(colors[i]))
            gradient.setColorAt(1, QColor(colors[i]).lighter(150))
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(gradient)
            painter.drawRoundedRect(x, y, bar_width, bar_height, 3, 3)


class MusicPlayerPage(QWidget):
    """音乐播放详情页面"""
    back_to_list = pyqtSignal()  # 返回列表信号
    song_changed = pyqtSignal(int)  # 歌曲切换信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(240, 320)
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0c1929, stop:0.5 #1a3a5c, stop:1 #0d2137);
        """)
        
        # 播放状态
        self.process = None
        self.is_playing = False
        self.is_paused = False
        self.music_names = []
        self.music_index = 0
        self.file_path = ""
        
        # 播放时间
        self.play_start_time = 0
        self.current_time = 0
        self.total_duration = 180  # 默认3分钟，实际会更新
        self.paused_time = 0  # 暂停时的累计时间
        
        # 定时器
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self._update_progress)
        
        self.process_check_timer = QTimer()
        self.process_check_timer.timeout.connect(self._check_process)
        self.process_check_timer.start(1000)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        # 顶部导航
        header = QFrame()
        header.setFixedHeight(36)
        header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #4facfe, stop:1 #00f2fe);
            border-radius: 10px;
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 4, 10, 4)
        
        back_label = QLabel("<")
        back_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background: transparent;")
        header_layout.addWidget(back_label)
        
        title = QLabel("Now Playing")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: white; font-size: 13px; font-weight: bold; background: transparent;")
        header_layout.addWidget(title, 1)
        
        home_label = QLabel("H")
        home_label.setStyleSheet("color: white; font-size: 12px; font-weight: bold; background: transparent;")
        header_layout.addWidget(home_label)
        
        layout.addWidget(header)
        
        # 唱片动画
        disc_container = QWidget()
        disc_layout = QHBoxLayout(disc_container)
        disc_layout.setContentsMargins(0, 5, 0, 5)
        
        self.rotating_disc = RotatingDisc()
        disc_layout.addStretch()
        disc_layout.addWidget(self.rotating_disc)
        disc_layout.addStretch()
        
        layout.addWidget(disc_container)
        
        # 歌曲名称
        self.song_name_label = QLabel("未知歌曲")
        self.song_name_label.setAlignment(Qt.AlignCenter)
        self.song_name_label.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
            background: transparent;
            padding: 5px;
        """)
        self.song_name_label.setWordWrap(True)
        layout.addWidget(self.song_name_label)
        
        # 音乐频谱动画
        bars_container = QWidget()
        bars_layout = QHBoxLayout(bars_container)
        bars_layout.setContentsMargins(0, 0, 0, 0)
        
        self.music_bars = MusicBars()
        bars_layout.addStretch()
        bars_layout.addWidget(self.music_bars)
        bars_layout.addStretch()
        
        layout.addWidget(bars_container)
        
        # 进度条区域
        progress_frame = QFrame()
        progress_frame.setStyleSheet("background: transparent;")
        progress_layout = QVBoxLayout(progress_frame)
        progress_layout.setContentsMargins(5, 5, 5, 5)
        progress_layout.setSpacing(4)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(255,255,255,0.1);
                border-radius: 3px;
                border: none;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4facfe, stop:1 #00f2fe);
                border-radius: 3px;
            }
        """)
        progress_layout.addWidget(self.progress_bar)
        
        # 时间显示
        time_layout = QHBoxLayout()
        self.current_time_label = QLabel("0:00")
        self.current_time_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 10px; background: transparent;")
        time_layout.addWidget(self.current_time_label)
        
        time_layout.addStretch()
        
        self.total_time_label = QLabel("0:00")
        self.total_time_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 10px; background: transparent;")
        time_layout.addWidget(self.total_time_label)
        
        progress_layout.addLayout(time_layout)
        layout.addWidget(progress_frame)
        
        # 控制按钮区域
        controls_frame = QFrame()
        controls_frame.setFixedHeight(60)
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(15, 5, 15, 5)
        
        # 上一首按钮
        self.prev_btn = QLabel("|<")
        self.prev_btn.setFixedSize(45, 45)
        self.prev_btn.setAlignment(Qt.AlignCenter)
        self.prev_btn.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
            background: rgba(255,255,255,0.1);
            border-radius: 22px;
        """)
        controls_layout.addWidget(self.prev_btn)
        
        controls_layout.addStretch()
        
        # 播放/暂停按钮
        self.play_btn = QLabel(">")
        self.play_btn.setFixedSize(55, 55)
        self.play_btn.setAlignment(Qt.AlignCenter)
        self.play_btn.setStyleSheet("""
            color: white;
            font-size: 20px;
            font-weight: bold;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #4facfe, stop:1 #00f2fe);
            border-radius: 27px;
        """)
        controls_layout.addWidget(self.play_btn)
        
        controls_layout.addStretch()
        
        # 下一首按钮
        self.next_btn = QLabel(">|")
        self.next_btn.setFixedSize(45, 45)
        self.next_btn.setAlignment(Qt.AlignCenter)
        self.next_btn.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
            background: rgba(255,255,255,0.1);
            border-radius: 22px;
        """)
        controls_layout.addWidget(self.next_btn)
        
        layout.addWidget(controls_frame)
        
        # 当前播放信息
        info_label = QLabel("Loop Mode")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 9px; background: transparent;")
        layout.addWidget(info_label)
        
        # 底部提示
        hint_label = QLabel("</>:Switch | OK:Pause | HOME:Back")
        hint_label.setFixedHeight(20)
        hint_label.setAlignment(Qt.AlignCenter)
        hint_label.setStyleSheet("""
            color: rgba(255,255,255,0.4);
            font-size: 9px;
            background: rgba(0,0,0,0.2);
            border-radius: 5px;
        """)
        layout.addWidget(hint_label)
    
    def set_music_data(self, music_names, music_index, file_path):
        """设置音乐数据"""
        self.music_names = music_names
        self.music_index = music_index
        self.file_path = file_path
        self._update_song_display()
    
    def _update_song_display(self):
        """更新歌曲显示"""
        if self.music_names and 0 <= self.music_index < len(self.music_names):
            name = self.music_names[self.music_index]
            # 去掉扩展名
            display_name = os.path.splitext(name)[0]
            if len(display_name) > 20:
                display_name = display_name[:18] + "..."
            self.song_name_label.setText(display_name)
        else:
            self.song_name_label.setText("未知歌曲")
    
    def _format_time(self, seconds):
        """格式化时间"""
        minutes = int(seconds) // 60
        secs = int(seconds) % 60
        return f"{minutes}:{secs:02d}"
    
    def _get_audio_duration(self, file_path):
        """使用 ffprobe 获取音频时长"""
        try:
            # 使用 ffprobe 获取时长
            cmd = f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{file_path}"'
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                duration = float(result.stdout.strip())
                return int(duration)
        except Exception as e:
            print(f"获取时长失败: {e}")
        
        # 默认返回 0，表示未知时长
        return 0
    
    def _update_progress(self):
        """更新进度条"""
        if self.is_playing and not self.is_paused:
            self.current_time = self.paused_time + (time.time() - self.play_start_time)
            
            # 更新当前时间显示
            self.current_time_label.setText(self._format_time(self.current_time))
            
            # 只有知道总时长时才更新进度条
            if self.total_duration > 0:
                progress = min(100, int(self.current_time / self.total_duration * 100))
                self.progress_bar.setValue(progress)
    
    def _check_process(self):
        """检查播放进程状态"""
        if self.process and self.is_playing and not self.is_paused:
            ret = self.process.poll()
            if ret is not None:
                # 播放结束，自动下一首
                self.process = None
                self.is_playing = False
                self._play_next()
    
    def start_play(self):
        """开始播放当前歌曲"""
        self.stop_play()
        
        if not self.music_names:
            return
        
        music_path = os.path.join(self.file_path, self.music_names[self.music_index])
        if not os.path.exists(music_path):
            return
        
        # 获取音频实际时长
        self.total_duration = self._get_audio_duration(music_path)
        if self.total_duration > 0:
            self.total_time_label.setText(self._format_time(self.total_duration))
        else:
            self.total_time_label.setText("--:--")
        
        command = f'ffmpeg -i "{music_path}" -f s16le -acodec pcm_s16le -ar 44100 -ac 2 - 2>/dev/null | aplay -f S16_LE -r 44100 -c 2 -q'
        
        try:
            self.process = subprocess.Popen(
                command,
                shell=True,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid
            )
            self.is_playing = True
            self.is_paused = False
            self.play_start_time = time.time()
            self.paused_time = 0
            self.current_time = 0
            
            # 启动动画
            self.rotating_disc.start_rotation()
            self.music_bars.start_animation()
            self.progress_timer.start(500)
            
            # 更新按钮
            self.play_btn.setText("||")
            self._update_song_display()
            
        except Exception as e:
            print(f"播放失败: {e}")
    
    def stop_play(self):
        """停止播放"""
        if self.process:
            try:
                if self.is_paused:
                    os.killpg(os.getpgid(self.process.pid), signal.SIGCONT)
                os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
                self.process.wait(timeout=0.5)
            except:
                try:
                    os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
                except:
                    pass
            self.process = None
        
        # 强制杀死可能残留的音频进程
        try:
            os.system("killall -9 aplay 2>/dev/null")
            os.system("killall -9 ffmpeg 2>/dev/null")
        except:
            pass
        
        self.is_playing = False
        self.is_paused = False
        self.rotating_disc.stop_rotation()
        self.music_bars.stop_animation()
        self.progress_timer.stop()
        self.play_btn.setText(">")
        self.progress_bar.setValue(0)
        self.current_time_label.setText("0:00")
    
    def toggle_play(self):
        """切换播放/暂停"""
        if not self.is_playing:
            self.start_play()
        elif self.is_paused:
            self._resume()
        else:
            self._pause()
    
    def _pause(self):
        """暂停"""
        if self.process and self.is_playing:
            try:
                os.killpg(os.getpgid(self.process.pid), signal.SIGSTOP)
                self.is_paused = True
                self.paused_time = self.current_time
                self.rotating_disc.stop_rotation()
                self.music_bars.stop_animation()
                self.play_btn.setText(">")
            except:
                pass
    
    def _resume(self):
        """继续"""
        if self.process and self.is_paused:
            try:
                os.killpg(os.getpgid(self.process.pid), signal.SIGCONT)
                self.is_paused = False
                self.play_start_time = time.time()
                self.rotating_disc.start_rotation()
                self.music_bars.start_animation()
                self.play_btn.setText("||")
            except:
                pass
    
    def _play_next(self):
        """播放下一首"""
        if not self.music_names:
            return
        self.music_index = (self.music_index + 1) % len(self.music_names)
        self._update_song_display()
        self.song_changed.emit(self.music_index)
        QTimer.singleShot(300, self.start_play)
    
    def _play_prev(self):
        """播放上一首"""
        if not self.music_names:
            return
        self.music_index = (self.music_index - 1) % len(self.music_names)
        self._update_song_display()
        self.song_changed.emit(self.music_index)
        QTimer.singleShot(300, self.start_play)
    
    def handle_home_key(self):
        """处理 home 键"""
        self.stop_play()
        self.back_to_list.emit()
        return True
    
    def handle_key(self, key):
        """处理按键"""
        if key == "prev":
            self._play_prev()
        elif key == "next":
            self._play_next()
        elif key == "enter":
            self.toggle_play()
    
    def showEvent(self, event):
        super().showEvent(event)
        # 进入页面自动播放
        QTimer.singleShot(200, self.start_play)
    
    def hideEvent(self, event):
        super().hideEvent(event)
        self.stop_play()
    
    def closeEvent(self, event):
        self.stop_play()
        self.process_check_timer.stop()
        event.accept()
