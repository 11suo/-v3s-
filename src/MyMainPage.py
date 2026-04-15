from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import pyqtSignal, QTimer, QDateTime
from ui.Ui_MyMain import Ui_mymain
import traceback
import sys

class MyMainPage(QWidget):
    music_enter  = pyqtSignal()
    video_enter  = pyqtSignal()
    camera_enter = pyqtSignal()
    picture_enter = pyqtSignal()
   
    def __init__(self):
        try:
            super(MyMainPage, self).__init__()
            self.ui = Ui_mymain()
            self.ui.setupUi(self)
            self.enter_signal =[
                self.video_enter,
                self.music_enter,
                self.camera_enter,
                self.picture_enter
            ]
            self.buttons=[
                self.ui.pushButton_video,
                self.ui.pushButton_music,
                self.ui.pushButton_camera,
                self.ui.pushButton_picture
            ]
            
            self.original_styles = [btn.styleSheet() for btn in self.buttons]
            self.current_index = 0
            self.highlight_button(self.current_index)
            
            # 连接按钮信号
            for i, btn in enumerate(self.buttons):
                btn.clicked.connect(lambda _, idx=i: self.enter_signal[idx].emit())
            
            # 初始化时间显示
            self.update_time()
            
            # 设置定时器更新时间
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.update_time)
            self.timer.start(1000)  # 每秒更新一次
        except Exception as e:
            print(f"初始化错误: {e}")
            traceback.print_exc()
    
    def update_time(self):
        """更新时间和日期显示"""
        try:
            current_time = QDateTime.currentDateTime()
            time_str = current_time.toString("HH:mm")
            date_str = current_time.toString("yyyy-MM-dd")
            self.ui.label_time.setText(time_str)
            self.ui.label_date.setText(date_str)
        except Exception as e:
            print(f"更新时间错误: {e}")
            traceback.print_exc()
    
    def highlight_button(self, index):
        """高亮显示当前选中的按钮"""
        try:
            # 恢复所有按键之前样式表的配置
            for i, btn in enumerate(self.buttons):
                btn.setStyleSheet(self.original_styles[i])
            
            # 定义每个按钮的高亮渐变颜色
            highlight_colors = {
                0: "#388E3C",  # 视频按钮的高亮颜色（深绿色）
                1: "#1976D2",  # 音乐按钮的高亮颜色（深蓝色）
                2: "#F57C00",  # 拍照按钮的高亮颜色（深橙色）
                3: "#7B1FA2"   # 相册按钮的高亮颜色（深紫色）
            }
            
            # 高亮当前按钮
            if 0 <= index < len(self.buttons):
                # 获取按钮的原始背景颜色
                original_color = self.original_styles[index].split("background-color: ")[1].split(";" )[0]
                # 获取对应的高亮颜色
                highlight_color = highlight_colors.get(index, "#333333")
                
                highlight_style = self.original_styles[index].replace(
                    "background-color: " + original_color, 
                    "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 " + original_color + ", stop:1 " + highlight_color + ")", 
                    1
                ).replace(
                    "border-radius: 12px;", 
                    "border-radius: 12px; border: 2px solid #ffffff;", 
                    1
                )
                self.buttons[index].setStyleSheet(highlight_style)
                self.current_index = index
        except Exception as e:
            print(f"高亮显示错误: {e}")
            traceback.print_exc()
    
    def handle_key(self, key):
        """处理按键事件"""
        try:
            if key == "prev":  # 上一个
                self.current_index = (self.current_index - 1) % len(self.buttons)
                self.highlight_button(self.current_index)
            elif key == "next":  # 下一个
                self.current_index = (self.current_index + 1) % len(self.buttons)
                self.highlight_button(self.current_index)
            elif key == "enter":  # 确认
                print("按键按下")
                if 0 <= self.current_index < len(self.buttons):
                    self.buttons[self.current_index].click()
            elif key == "home":  # 回家键
                pass
        except Exception as e:
            print(f"按键处理错误: {e}")
            traceback.print_exc()
