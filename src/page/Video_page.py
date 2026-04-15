# Video_page.py - 视频页面（二级页面）
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import pyqtSignal, QTimer
import subprocess
import os
import signal
import sys
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ui.Ui_Video import Ui_video


class VideoPage(QWidget):
    """视频播放页面 - 二级页面"""
    video_stop_signal = pyqtSignal()
    main_page = pyqtSignal()
    back_to_previous = pyqtSignal()

    def __init__(self, parent=None):
        super(VideoPage, self).__init__(parent)
        self.ui = Ui_video()
        self.ui.setupUi(self)
        self.setFixedSize(240, 320)

        self.process = None
        self.video_index = 0
        self.video_names = []
        self.file_path = "/v3s_py_project/video/"
        self.is_paused = False
        
        # 双击检测
        self.enter_click_count = 0
        self.click_timer = QTimer()
        self.click_timer.setSingleShot(True)
        self.click_timer.timeout.connect(self._handle_single_click)

        self.get_video_names(self.file_path)
        self.show_video_names()
        if self.video_names:
            self.ui.listWidget.setCurrentRow(self.video_index)
        self.ui.pushButton_start.clicked.connect(self.video_start)
        self.ui.listWidget.currentRowChanged.connect(self._on_selection_changed)
        self._update_now_playing()

    def _on_selection_changed(self, row):
        if row >= 0 and row < len(self.video_names):
            self.video_index = row
            self._update_now_playing()

    def _update_now_playing(self):
        if hasattr(self.ui, 'label_video_name') and self.video_names:
            name = self.video_names[self.video_index]
            if len(name) > 28:
                name = name[:25] + "..."
            self.ui.label_video_name.setText(name)
        elif hasattr(self.ui, 'label_video_name'):
            self.ui.label_video_name.setText("暂无视频文件")

    def video_start(self):
        if self.process:
            self.video_stop()
            return

        if not self.video_names:
            print("没有可播放的视频文件")
            return

        self.ui.pushButton_start.setText("停止")
        self.is_paused = False
        video_path = self.file_path + self.video_names[self.video_index]

        command = [
            "mplayer",
            "-vo", "fbdev2",
            "-vf", "scale=240:320",
            "-framedrop",
            "-fixed-vo",
            "-nocache",
            "-noborder",
            "-fs",
            "-quiet",
            "-slave",
            "-speed", "1.0",
            video_path
        ]

        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print(f"开始播放视频: {self.video_names[self.video_index]}")
        except Exception as e:
            print(f"视频播放失败: {e}")
            self.process = None
            self.ui.pushButton_start.setText("播放")

    def video_pause(self):
        """暂停/继续播放"""
        if self.process:
            try:
                self.process.stdin.write(b'pause\n')
                self.process.stdin.flush()
                self.is_paused = not self.is_paused
                if self.is_paused:
                    self.ui.pushButton_start.setText("继续")
                else:
                    self.ui.pushButton_start.setText("停止")
            except:
                pass

    def video_stop(self):
        if self.process:
            try:
                self.process.stdin.write(b'quit\n')
                self.process.stdin.flush()
                self.process.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                try:
                    self.process.terminate()
                    self.process.wait(timeout=0.3)
                except subprocess.TimeoutExpired:
                    try:
                        os.kill(self.process.pid, signal.SIGKILL)
                    except:
                        pass
                except:
                    pass
            except:
                try:
                    self.process.terminate()
                except:
                    pass
            finally:
                self.process = None
        self.is_paused = False
        self.ui.pushButton_start.setText("播放")

    def get_video_names(self, folder_path):
        """扫描视频文件"""
        self.video_names = []  # 清空列表
        if os.path.exists(folder_path):
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv')):
                        self.video_names.append(file)
        self.video_names.sort()

    def refresh_list(self):
        """刷新文件列表"""
        old_name = None
        if self.video_names and 0 <= self.video_index < len(self.video_names):
            old_name = self.video_names[self.video_index]
        
        self.get_video_names(self.file_path)
        self.show_video_names()
        
        # 尝试保持选中位置
        if old_name and old_name in self.video_names:
            self.video_index = self.video_names.index(old_name)
        elif self.video_names:
            self.video_index = min(self.video_index, len(self.video_names) - 1)
        else:
            self.video_index = 0
        
        if self.video_names:
            self.ui.listWidget.setCurrentRow(self.video_index)
        self._update_now_playing()

    def showEvent(self, event):
        """页面显示时刷新列表"""
        super().showEvent(event)
        self.refresh_list()

    def show_video_names(self):
        self.ui.listWidget.clear()
        for name in self.video_names:
            self.ui.listWidget.addItem(name)

    def _handle_single_click(self):
        """处理单击（延迟执行）"""
        if self.enter_click_count == 1:
            if self.process:
                self.video_pause()
            else:
                self.video_start()
        self.enter_click_count = 0

    def handle_key(self, key):
        if key == "prev":
            if self.video_names:
                if self.process:
                    self.video_stop()
                self.video_index = (self.video_index - 1) % len(self.video_names)
                self.ui.listWidget.setCurrentRow(self.video_index)

        elif key == "next":
            if self.video_names:
                if self.process:
                    self.video_stop()
                self.video_index = (self.video_index + 1) % len(self.video_names)
                self.ui.listWidget.setCurrentRow(self.video_index)

        elif key == "enter":
            self.enter_click_count += 1
            
            if self.enter_click_count == 1:
                # 第一次点击，启动定时器等待可能的双击
                self.click_timer.start(400)  # 400ms内检测双击
            elif self.enter_click_count >= 2:
                # 双击检测到
                self.click_timer.stop()
                self.enter_click_count = 0
                if self.process:
                    self.video_stop()

    def closeEvent(self, event):
        self.video_stop()
        event.accept()
