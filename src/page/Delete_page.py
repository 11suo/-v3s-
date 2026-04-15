# Delete_page.py - 文件删除页面（现代风格）
import os
from PyQt5.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                             QListWidget, QListWidgetItem, QFrame)
from PyQt5.QtCore import pyqtSignal, Qt, QTimer
from PyQt5.QtGui import QFont, QColor


class DeletePage(QWidget):
    """文件删除页面 - 现代风格"""
    main_page = pyqtSignal()
    back_to_type_list = pyqtSignal()  # 返回分类列表信号
    
    def __init__(self, parent=None):
        super(DeletePage, self).__init__(parent)
        self.setFixedSize(240, 320)
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a1a2e, stop:0.5 #16213e, stop:1 #0f3460);
        """)
        
        # 文件路径
        if os.path.exists("/v3s_py_project"):
            self.music_path = "/v3s_py_project/music"
            self.video_path = "/v3s_py_project/video"
            self.image_path = "/v3s_py_project/images"
        else:
            root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.music_path = os.path.join(root, "music")
            self.video_path = os.path.join(root, "video")
            self.image_path = os.path.join(root, "images")
        
        # 文件类型列表
        self.file_types = [
            {"name": "🎵 音乐文件", "path": self.music_path, "ext": [".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac"], "color": "#4facfe"},
            {"name": "🎬 视频文件", "path": self.video_path, "ext": [".mp4", ".avi", ".mkv", ".mov"], "color": "#ff6b6b"},
            {"name": "🖼️ 图片文件", "path": self.image_path, "ext": [".jpg", ".jpeg", ".png", ".bmp", ".gif"], "color": "#fa709a"},
        ]
        
        # 当前状态: 'type_list' 或 'file_list'
        self.current_state = 'type_list'
        self.current_type_index = 0
        self.current_file_index = 0
        self.current_files = []
        
        self._setup_ui()
        self._update_type_highlight()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)
        
        # 顶部导航栏
        self.header_frame = QFrame()
        self.header_frame.setFixedHeight(42)
        self.header_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #e94560, stop:1 #ff6b6b);
            border-radius: 12px;
        """)
        header_layout = QHBoxLayout(self.header_frame)
        header_layout.setContentsMargins(12, 6, 12, 6)
        
        self.back_label = QLabel("◀")
        self.back_label.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        header_layout.addWidget(self.back_label)
        
        self.title_label = QLabel("🗑️ 删除文件")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            color: white; 
            font-size: 15px; 
            font-weight: bold;
            background: transparent;
        """)
        header_layout.addWidget(self.title_label, 1)
        
        self.home_label = QLabel("⌂")
        self.home_label.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        header_layout.addWidget(self.home_label)
        
        layout.addWidget(self.header_frame)
        
        # 当前选择提示区域
        self.info_frame = QFrame()
        self.info_frame.setFixedHeight(45)
        self.info_frame.setStyleSheet("""
            background: rgba(233, 69, 96, 0.15);
            border-radius: 10px;
            border: 1px solid rgba(233, 69, 96, 0.3);
        """)
        info_layout = QVBoxLayout(self.info_frame)
        info_layout.setContentsMargins(10, 6, 10, 6)
        info_layout.setSpacing(2)
        
        self.info_title = QLabel("选择分类")
        self.info_title.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 9px; background: transparent;")
        info_layout.addWidget(self.info_title)
        
        self.info_content = QLabel("请选择要删除的文件类型")
        self.info_content.setStyleSheet("color: white; font-size: 11px; font-weight: bold; background: transparent;")
        info_layout.addWidget(self.info_content)
        
        layout.addWidget(self.info_frame)
        
        # 文件类型列表
        self.type_list = QListWidget()
        self.type_list.setStyleSheet("""
            QListWidget {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(233, 69, 96, 0.2);
                border-radius: 12px;
                outline: none;
                padding: 4px;
            }
            QListWidget::item {
                padding: 14px 10px;
                margin: 3px;
                border-radius: 8px;
                color: rgba(255,255,255,0.85);
                font-size: 13px;
                background: rgba(255,255,255,0.03);
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #e94560, stop:1 #ff6b6b);
                color: white;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background: rgba(233, 69, 96, 0.2);
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255,255,255,0.05);
                width: 4px;
                border-radius: 2px;
            }
            QScrollBar::handle:vertical {
                background: #e94560;
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        for ft in self.file_types:
            item = QListWidgetItem(ft["name"])
            self.type_list.addItem(item)
        layout.addWidget(self.type_list, 1)
        
        # 文件列表（初始隐藏）
        self.file_list = QListWidget()
        self.file_list.setStyleSheet("""
            QListWidget {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(233, 69, 96, 0.2);
                border-radius: 12px;
                outline: none;
                padding: 4px;
            }
            QListWidget::item {
                padding: 10px 8px;
                margin: 2px;
                border-radius: 6px;
                color: rgba(255,255,255,0.8);
                font-size: 11px;
                background: rgba(255,255,255,0.02);
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #e94560, stop:1 #ff6b6b);
                color: white;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background: rgba(233, 69, 96, 0.15);
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255,255,255,0.05);
                width: 4px;
                border-radius: 2px;
            }
            QScrollBar::handle:vertical {
                background: #e94560;
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        self.file_list.hide()
        layout.addWidget(self.file_list, 1)
        
        # 消息提示框
        self.msg_frame = QFrame()
        self.msg_frame.setFixedHeight(28)
        self.msg_frame.setStyleSheet("""
            background: rgba(67, 233, 123, 0.1);
            border-radius: 8px;
            border: 1px solid rgba(67, 233, 123, 0.2);
        """)
        msg_layout = QHBoxLayout(self.msg_frame)
        msg_layout.setContentsMargins(10, 4, 10, 4)
        
        self.msg_label = QLabel("")
        self.msg_label.setAlignment(Qt.AlignCenter)
        self.msg_label.setStyleSheet("color: #43e97b; font-size: 10px; background: transparent;")
        msg_layout.addWidget(self.msg_label)
        
        self.msg_frame.hide()
        layout.addWidget(self.msg_frame)
        
        # 底部提示
        self.hint_label = QLabel("▲▼选择 | ●确认 | HOME返回")
        self.hint_label.setFixedHeight(22)
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setStyleSheet("""
            color: rgba(255,255,255,0.4);
            font-size: 9px;
            background: rgba(0,0,0,0.2);
            border-radius: 6px;
            padding: 2px;
        """)
        layout.addWidget(self.hint_label)
    
    def _show_message(self, msg, success=True):
        """显示消息提示"""
        self.msg_label.setText(msg)
        if success:
            self.msg_frame.setStyleSheet("""
                background: rgba(67, 233, 123, 0.15);
                border-radius: 8px;
                border: 1px solid rgba(67, 233, 123, 0.3);
            """)
            self.msg_label.setStyleSheet("color: #43e97b; font-size: 10px; background: transparent;")
        else:
            self.msg_frame.setStyleSheet("""
                background: rgba(233, 69, 96, 0.15);
                border-radius: 8px;
                border: 1px solid rgba(233, 69, 96, 0.3);
            """)
            self.msg_label.setStyleSheet("color: #e94560; font-size: 10px; background: transparent;")
        
        self.msg_frame.show()
        QTimer.singleShot(2000, self.msg_frame.hide)
    
    def _update_type_highlight(self):
        """更新文件类型高亮"""
        self.type_list.setCurrentRow(self.current_type_index)
        ft = self.file_types[self.current_type_index]
        self.info_content.setText(ft["name"])
    
    def _update_file_highlight(self):
        """更新文件高亮"""
        if self.current_files:
            self.file_list.setCurrentRow(self.current_file_index)
            self.info_content.setText(self.current_files[self.current_file_index])
    
    def _show_file_list(self):
        """显示文件列表"""
        ft = self.file_types[self.current_type_index]
        self.current_files = []
        
        # 扫描文件
        if os.path.exists(ft["path"]):
            for f in os.listdir(ft["path"]):
                ext = os.path.splitext(f)[1].lower()
                if ext in ft["ext"]:
                    self.current_files.append(f)
        
        self.current_files.sort()
        
        # 更新列表
        self.file_list.clear()
        if self.current_files:
            for f in self.current_files:
                # 截断过长的文件名
                display_name = f if len(f) <= 28 else f[:25] + "..."
                item = QListWidgetItem(display_name)
                item.setData(Qt.UserRole, f)  # 存储完整文件名
                self.file_list.addItem(item)
            self.current_file_index = 0
            self._update_file_highlight()
        else:
            item = QListWidgetItem("📭 暂无文件")
            item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
            item.setTextAlignment(Qt.AlignCenter)
            self.file_list.addItem(item)
        
        # 切换显示
        self.type_list.hide()
        self.file_list.show()
        self.current_state = 'file_list'
        
        # 更新标题和提示
        self.title_label.setText(ft["name"])
        self.info_title.setText("当前文件")
        if self.current_files:
            self.info_content.setText(self.current_files[0])
        else:
            self.info_content.setText("无可删除文件")
        self.hint_label.setText("▲▼选择 | ●删除 | HOME返回")
        
        # 更新头部颜色
        self.header_frame.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {ft['color']}, stop:1 {ft['color']}88);
            border-radius: 12px;
        """)
    
    def _show_type_list(self):
        """返回文件类型列表"""
        self.file_list.hide()
        self.type_list.show()
        self.current_state = 'type_list'
        
        # 恢复标题和提示
        self.title_label.setText("🗑️ 删除文件")
        self.info_title.setText("选择分类")
        self.info_content.setText(self.file_types[self.current_type_index]["name"])
        self.hint_label.setText("▲▼选择 | ●确认 | HOME返回")
        
        # 恢复头部颜色
        self.header_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #e94560, stop:1 #ff6b6b);
            border-radius: 12px;
        """)
        
        self._update_type_highlight()
    
    def _delete_current_file(self):
        """删除当前选中的文件"""
        if not self.current_files or self.current_file_index >= len(self.current_files):
            self._show_message("无文件可删除", False)
            return
        
        ft = self.file_types[self.current_type_index]
        filename = self.current_files[self.current_file_index]
        filepath = os.path.join(ft["path"], filename)
        
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                self._show_message(f"✓ 已删除", True)
                
                # 更新列表
                self.current_files.pop(self.current_file_index)
                self.file_list.takeItem(self.current_file_index)
                
                if self.current_files:
                    if self.current_file_index >= len(self.current_files):
                        self.current_file_index = len(self.current_files) - 1
                    self._update_file_highlight()
                else:
                    item = QListWidgetItem("📭 暂无文件")
                    item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
                    item.setTextAlignment(Qt.AlignCenter)
                    self.file_list.addItem(item)
                    self.info_content.setText("无可删除文件")
            else:
                self._show_message("文件不存在", False)
        except Exception as e:
            self._show_message("删除失败", False)
            print(f"删除错误: {e}")
    
    def handle_home_key(self):
        """处理 home 键，返回 True 表示已处理，False 表示未处理"""
        if self.current_state == 'file_list':
            # 在文件列表按 home 返回分类列表
            self._show_type_list()
            return True  # 已处理
        else:
            # 在分类列表，不处理，让 PageManager 处理
            return False
    
    def handle_key(self, key):
        """处理按键"""
        if self.current_state == 'type_list':
            if key == "prev":
                self.current_type_index = (self.current_type_index - 1) % len(self.file_types)
                self._update_type_highlight()
            elif key == "next":
                self.current_type_index = (self.current_type_index + 1) % len(self.file_types)
                self._update_type_highlight()
            elif key == "enter":
                self._show_file_list()
            # home 键由 handle_home_key 处理
        
        elif self.current_state == 'file_list':
            if key == "prev":
                if self.current_files:
                    self.current_file_index = (self.current_file_index - 1) % len(self.current_files)
                    self._update_file_highlight()
            elif key == "next":
                if self.current_files:
                    self.current_file_index = (self.current_file_index + 1) % len(self.current_files)
                    self._update_file_highlight()
            elif key == "enter":
                self._delete_current_file()
            # home 键由 handle_home_key 处理
    
    def showEvent(self, event):
        """页面显示时重置状态"""
        super().showEvent(event)
        self._show_type_list()
        self.msg_frame.hide()
