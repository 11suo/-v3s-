# Picture_page.py - 图片页面（二级页面）
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import pyqtSignal, QTimer
import os
import subprocess
import signal
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ui.Ui_Picture import Ui_picture


class PicturePage(QWidget):
    """图片浏览页面 - 二级页面"""
    picture_close_signal = pyqtSignal()
    main_page = pyqtSignal()
    back_to_previous = pyqtSignal()

    def __init__(self, parent=None):
        super(PicturePage, self).__init__(parent)
        self.ui = Ui_picture()
        self.ui.setupUi(self)
        self.setFixedSize(240, 320)

        self.process = None
        self.picture_index = 0
        self.picture_names = []
        self.file_path = "/v3s_py_project/images/"
        
        # 双击检测
        self.enter_click_count = 0
        self.click_timer = QTimer()
        self.click_timer.setSingleShot(True)
        self.click_timer.timeout.connect(self._handle_single_click)

        self.get_picture_names(self.file_path)
        self.show_picture_names()
        if self.picture_names:
            self.ui.listWidget.setCurrentRow(self.picture_index)
        self.ui.listWidget.currentRowChanged.connect(self._on_selection_changed)
        self._update_current_picture()

    def _on_selection_changed(self, row):
        if row >= 0 and row < len(self.picture_names):
            self.picture_index = row
            self._update_current_picture()

    def _update_current_picture(self):
        if hasattr(self.ui, 'label_picture_name') and self.picture_names:
            name = self.picture_names[self.picture_index]
            if len(name) > 28:
                name = name[:25] + "..."
            self.ui.label_picture_name.setText(name)
        elif hasattr(self.ui, 'label_picture_name'):
            self.ui.label_picture_name.setText("暂无图片文件")

    def picture_show(self):
        if self.process:
            return

        if not self.picture_names:
            print("没有可显示的图片文件")
            return

        picture_path = self.file_path + self.picture_names[self.picture_index]
        command = [
            'ffmpeg',
            '-i', picture_path,
            '-vf', 'scale=240:320',
            '-pix_fmt', 'rgb565le',
            '-f', 'fbdev',
            '/dev/fb0'
        ]

        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print(f"显示图片: {self.picture_names[self.picture_index]}")
        except Exception as e:
            print(f"图片显示失败: {e}")
            self.process = None

    def picture_close(self):
        if self.process:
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
            self.process = None

    def get_picture_names(self, folder_path):
        """扫描图片文件"""
        self.picture_names = []  # 清空列表
        if os.path.exists(folder_path):
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith(('.jpg', '.png', '.jpeg', '.bmp', '.gif')):
                        self.picture_names.append(file)
        self.picture_names.sort()

    def refresh_list(self):
        """刷新文件列表"""
        old_name = None
        if self.picture_names and 0 <= self.picture_index < len(self.picture_names):
            old_name = self.picture_names[self.picture_index]
        
        self.get_picture_names(self.file_path)
        self.show_picture_names()
        
        # 尝试保持选中位置
        if old_name and old_name in self.picture_names:
            self.picture_index = self.picture_names.index(old_name)
        elif self.picture_names:
            self.picture_index = min(self.picture_index, len(self.picture_names) - 1)
        else:
            self.picture_index = 0
        
        if self.picture_names:
            self.ui.listWidget.setCurrentRow(self.picture_index)
        self._update_current_picture()

    def showEvent(self, event):
        """页面显示时刷新列表"""
        super().showEvent(event)
        self.refresh_list()

    def show_picture_names(self):
        self.ui.listWidget.clear()
        for name in self.picture_names:
            self.ui.listWidget.addItem(name)

    def _handle_single_click(self):
        """处理单击（延迟执行）"""
        if self.enter_click_count == 1:
            if not self.process:
                self.picture_show()
        self.enter_click_count = 0

    def handle_key(self, key):
        if key == "prev":
            if self.picture_names:
                if self.process:
                    self.picture_close()
                    self.picture_index = (self.picture_index - 1) % len(self.picture_names)
                    self.ui.listWidget.setCurrentRow(self.picture_index)
                    self.picture_show()
                else:
                    self.picture_index = (self.picture_index - 1) % len(self.picture_names)
                    self.ui.listWidget.setCurrentRow(self.picture_index)

        elif key == "next":
            if self.picture_names:
                if self.process:
                    self.picture_close()
                    self.picture_index = (self.picture_index + 1) % len(self.picture_names)
                    self.ui.listWidget.setCurrentRow(self.picture_index)
                    self.picture_show()
                else:
                    self.picture_index = (self.picture_index + 1) % len(self.picture_names)
                    self.ui.listWidget.setCurrentRow(self.picture_index)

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
                    self.picture_close()

    def closeEvent(self, event):
        self.picture_close()
        event.accept()
