# MyMain_page.py - 主页面（环形切换版本）
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import pyqtSignal, Qt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ui.Ui_MyMain import Ui_mymain


class MyMainPage(QWidget):
    """主页面 - 环形切换UI"""
    music_enter = pyqtSignal()
    video_enter = pyqtSignal()
    camera_enter = pyqtSignal()
    picture_enter = pyqtSignal()

    def __init__(self, parent=None):
        super(MyMainPage, self).__init__(parent)
        self.ui = Ui_mymain()
        self.ui.setupUi(self)
        self.setFixedSize(240, 320)

        self.enter_signal = [
            self.music_enter,
            self.video_enter,
            self.camera_enter,
            self.picture_enter
        ]

        self.buttons = [
            self.ui.pushButton_music,
            self.ui.pushButton_video,
            self.ui.pushButton_camera,
            self.ui.pushButton_picture
        ]

        # 页面指示器点
        self.dots = []
        if hasattr(self.ui, 'label_dot1'):
            self.dots = [
                self.ui.label_dot1,
                self.ui.label_dot2,
                self.ui.label_dot3,
                self.ui.label_dot4,
                self.ui.label_dot5
            ]

        for btn in self.buttons:
            btn.setFocusPolicy(Qt.NoFocus)

        self.original_styles = [btn.styleSheet() for btn in self.buttons]
        self.current_index = 0
        self.highlight_button(self.current_index)

        for i, btn in enumerate(self.buttons):
            btn.clicked.connect(lambda checked, idx=i: self.enter_signal[idx].emit())

    def update_page_indicator(self, page_index):
        """更新页面指示器"""
        if not self.dots:
            return
        
        colors = ["#667eea", "#4facfe", "#ff6b6b", "#43e97b", "#fa709a"]
        
        for i, dot in enumerate(self.dots):
            if i == page_index:
                dot.setStyleSheet(f"""
                    background: {colors[i]};
                    border-radius: 6px;
                    border: 2px solid white;
                """)
                dot.setFixedSize(12, 12)
            else:
                dot.setStyleSheet("""
                    background: rgba(255,255,255,0.4);
                    border-radius: 5px;
                """)
                dot.setFixedSize(10, 10)

    def highlight_button(self, index):
        """高亮显示当前选中的按钮"""
        for i, btn in enumerate(self.buttons):
            btn.setStyleSheet(self.original_styles[i])

        highlight_style = """
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #f39c12, stop:1 #e67e22);
            color: white;
            border: 3px solid #fff;
            border-radius: 15px;
            font-size: 16px;
            font-weight: bold;
        """

        if 0 <= index < len(self.buttons):
            self.buttons[index].setStyleSheet(highlight_style)
            self.current_index = index

    def handle_key(self, key):
        """处理按键事件"""
        if key == "prev":
            new_index = (self.current_index - 1) % len(self.buttons)
            self.highlight_button(new_index)
            print(f"上键按下，当前选择: {new_index}")

        elif key == "next":
            new_index = (self.current_index + 1) % len(self.buttons)
            self.highlight_button(new_index)
            print(f"下键按下，当前选择: {new_index}")

        elif key == "enter":
            print(f"确认键按下，进入: {self.current_index}")
            self.buttons[self.current_index].click()

        elif key == "home":
            print("主页键按下")

    def handle_enter(self):
        """处理确认键"""
        self.buttons[self.current_index].click()
