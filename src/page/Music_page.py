# Music_page.py - 音乐列表页面
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import pyqtSignal, QTimer
import os
import subprocess
import signal
import time
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ui.Ui_Music import Ui_music


class MusicPage(QWidget):
    """音乐列表页面"""
    main_page = pyqtSignal()
    enter_player_page = pyqtSignal()  # 进入播放器页面信号

    def __init__(self, parent=None):
        super(MusicPage, self).__init__(parent)
        self.ui = Ui_music()
        self.ui.setupUi(self)
        self.setFixedSize(240, 320)

        self.process = None
        self.music_index = 0
        self.music_names = []
        self.is_playing = False
        self.is_paused = False
        self.file_path = "/v3s_py_project/music/"
        
        # 播放控制
        self.play_start_time = 0  # 播放开始时间
        self.min_play_duration = 2  # 最小播放时长（秒），防止快速切换
        self.loop_mode = True  # 循环播放模式
        self.auto_next_pending = False  # 是否有待执行的自动下一首

        # 进程状态检查
        self.process_check_timer = QTimer()
        self.process_check_timer.timeout.connect(self.check_process_status)
        self.process_check_timer.start(1000)

        self.get_music_names(self.file_path)
        self.show_music_names()
        if self.music_names:
            self.ui.listWidget.setCurrentRow(self.music_index)
        self.ui.pushButton_start.clicked.connect(self.toggle_play)
        self.ui.listWidget.currentRowChanged.connect(self._on_selection_changed)
        
        self.update_button_text()
        self._update_now_playing()

    def _on_selection_changed(self, row):
        if row >= 0 and row < len(self.music_names):
            self.music_index = row
            self._update_now_playing()

    def _update_now_playing(self):
        if hasattr(self.ui, 'label_song_name') and self.music_names:
            name = self.music_names[self.music_index]
            if len(name) > 28:
                name = name[:25] + "..."
            self.ui.label_song_name.setText(name)
        elif hasattr(self.ui, 'label_song_name'):
            self.ui.label_song_name.setText("暂无音乐文件")

    def check_process_status(self):
        """检查播放进程状态"""
        # 如果有待执行的自动下一首，跳过检查
        if self.auto_next_pending:
            return
            
        if self.process and self.is_playing and not self.is_paused:
            ret = self.process.poll()
            if ret is not None:
                # 计算播放时长
                play_duration = time.time() - self.play_start_time
                print(f"播放结束，时长: {play_duration:.1f}秒，返回码: {ret}")
                
                self.process = None
                self.is_playing = False
                self.update_button_text()
                
                # 返回码非0且播放时间很短，可能是播放失败
                if ret != 0 and play_duration < self.min_play_duration:
                    print("播放失败，停止自动切换")
                    return
                
                # 自动播放下一首
                if self.loop_mode:
                    self.play_next_song()

    def update_button_text(self):
        self.ui.pushButton_start.setText("播放")

    def toggle_play(self):
        """切换播放 - 进入播放器页面"""
        # 发送信号进入播放器页面，由播放器页面负责播放
        self.enter_player_page.emit()

    def music_play(self):
        """播放音乐 - 使用ffmpeg解码 + aplay播放"""
        self.music_stop()
        self.auto_next_pending = False
        
        # 等待音频设备释放
        time.sleep(0.2)

        if not self.music_names:
            print("没有音乐文件")
            return

        music_path = os.path.join(self.file_path, self.music_names[self.music_index])
        if not os.path.exists(music_path):
            print(f"文件不存在: {music_path}")
            return

        # 使用ffmpeg解码，输出到aplay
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
            self.update_button_text()
            self._update_now_playing()
            print(f"播放: {self.music_names[self.music_index]}")

        except Exception as e:
            print(f"播放失败: {e}")
            self.process = None
            self.is_playing = False
            self.update_button_text()

    def music_pause(self):
        """暂停"""
        if self.process and self.is_playing and not self.is_paused:
            try:
                pgid = os.getpgid(self.process.pid)
                os.killpg(pgid, signal.SIGSTOP)
                self.is_paused = True
                self.update_button_text()
                print("已暂停")
            except Exception as e:
                print(f"暂停失败: {e}")

    def music_resume(self):
        """继续"""
        if self.process and self.is_paused:
            try:
                pgid = os.getpgid(self.process.pid)
                os.killpg(pgid, signal.SIGCONT)
                self.is_paused = False
                self.update_button_text()
                print("继续播放")
            except Exception as e:
                print(f"继续失败: {e}")

    def music_stop(self):
        """停止播放"""
        self.auto_next_pending = False
        
        if self.process:
            try:
                if self.is_paused:
                    try:
                        os.killpg(os.getpgid(self.process.pid), signal.SIGCONT)
                    except:
                        pass
                
                # 先尝试 SIGTERM
                try:
                    pgid = os.getpgid(self.process.pid)
                    os.killpg(pgid, signal.SIGTERM)
                except:
                    pass
                
                try:
                    self.process.wait(timeout=0.5)
                except:
                    # 强制 SIGKILL
                    try:
                        pgid = os.getpgid(self.process.pid)
                        os.killpg(pgid, signal.SIGKILL)
                    except:
                        pass
                    try:
                        self.process.kill()
                    except:
                        pass
            except Exception as e:
                print(f"停止进程异常: {e}")
            finally:
                self.process = None
        
        # 清理可能残留的 aplay 进程
        try:
            os.system("killall -9 aplay 2>/dev/null")
        except:
            pass
        
        self.is_playing = False
        self.is_paused = False
        self.play_start_time = 0
        self.update_button_text()

    def play_next_song(self):
        """播放下一首"""
        if not self.music_names:
            return
        
        self.auto_next_pending = True
        self.music_index = (self.music_index + 1) % len(self.music_names)
        self.ui.listWidget.setCurrentRow(self.music_index)
        
        def do_play():
            self.auto_next_pending = False
            self.music_play()
        
        QTimer.singleShot(500, do_play)

    def get_music_names(self, folder_path):
        """扫描音乐文件"""
        self.music_names = []  # 清空列表
        if os.path.exists(folder_path):
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith(('.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac')):
                        self.music_names.append(file)
        self.music_names.sort()

    def refresh_list(self):
        """刷新文件列表"""
        old_name = None
        if self.music_names and 0 <= self.music_index < len(self.music_names):
            old_name = self.music_names[self.music_index]
        
        self.get_music_names(self.file_path)
        self.show_music_names()
        
        # 尝试保持选中位置
        if old_name and old_name in self.music_names:
            self.music_index = self.music_names.index(old_name)
        elif self.music_names:
            self.music_index = min(self.music_index, len(self.music_names) - 1)
        else:
            self.music_index = 0
        
        if self.music_names:
            self.ui.listWidget.setCurrentRow(self.music_index)
        self._update_now_playing()

    def showEvent(self, event):
        """页面显示时刷新列表"""
        super().showEvent(event)
        self.refresh_list()

    def show_music_names(self):
        self.ui.listWidget.clear()
        for name in self.music_names:
            self.ui.listWidget.addItem(name)

    def handle_key(self, key):
        if key == "prev":
            # 上一首（只切换选择，不播放）
            if self.music_names:
                self.music_index = (self.music_index - 1) % len(self.music_names)
                self.ui.listWidget.setCurrentRow(self.music_index)

        elif key == "next":
            # 下一首（只切换选择，不播放）
            if self.music_names:
                self.music_index = (self.music_index + 1) % len(self.music_names)
                self.ui.listWidget.setCurrentRow(self.music_index)

        elif key == "enter":
            # 进入播放器页面
            self.enter_player_page.emit()

    def showEvent(self, event):
        super().showEvent(event)
        if self.process and self.process.poll() is not None:
            self.process = None
            self.is_playing = False
            self.is_paused = False
            self.update_button_text()

    def hideEvent(self, event):
        super().hideEvent(event)
        self.music_stop()

    def closeEvent(self, event):
        self.process_check_timer.stop()
        self.music_stop()
        event.accept()
