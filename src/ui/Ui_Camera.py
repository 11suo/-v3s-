# -*- coding: utf-8 -*-
# 相机页面UI - 优化版（兼容嵌入式屏幕）
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QFont


class IconButton(QtWidgets.QPushButton):
    """自定义图标按钮 - 使用QPainter绘制"""
    def __init__(self, icon_type, text, parent=None):
        super().__init__(parent)
        self.icon_type = icon_type
        self.btn_text = text
        
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w, h = self.width(), self.height()
        
        # 绘制图标（上半部分）
        icon_y = 6
        icon_size = 18
        cx = w // 2
        
        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.setBrush(Qt.NoBrush)
        
        if self.icon_type == "camera":
            # 相机图标
            painter.drawRoundedRect(cx - 10, icon_y + 3, 20, 14, 2, 2)
            painter.setBrush(QColor(255, 255, 255))
            painter.drawEllipse(cx - 4, icon_y + 6, 8, 8)
            painter.drawRect(cx - 4, icon_y, 8, 4)
            
        elif self.icon_type == "video":
            # 录像图标（摄像机）
            painter.drawRoundedRect(cx - 10, icon_y + 2, 14, 12, 2, 2)
            # 三角形镜头
            points = [
                QtCore.QPoint(cx + 5, icon_y + 4),
                QtCore.QPoint(cx + 12, icon_y + 1),
                QtCore.QPoint(cx + 12, icon_y + 15),
                QtCore.QPoint(cx + 5, icon_y + 12),
            ]
            painter.setBrush(QColor(255, 255, 255))
            painter.drawPolygon(QtGui.QPolygon(points))
            
        elif self.icon_type == "gallery":
            # 图库图标
            painter.drawRoundedRect(cx - 10, icon_y + 2, 20, 14, 2, 2)
            # 山形
            painter.setBrush(QColor(255, 255, 255))
            points = [
                QtCore.QPoint(cx - 7, icon_y + 13),
                QtCore.QPoint(cx - 2, icon_y + 7),
                QtCore.QPoint(cx + 2, icon_y + 10),
                QtCore.QPoint(cx + 7, icon_y + 5),
                QtCore.QPoint(cx + 7, icon_y + 13),
            ]
            painter.drawPolygon(QtGui.QPolygon(points))
            # 太阳
            painter.drawEllipse(cx + 3, icon_y + 4, 4, 4)
        
        # 绘制文字（下半部分）
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("sans-serif", 9, QFont.Bold))
        painter.drawText(QtCore.QRect(0, h - 18, w, 16), QtCore.Qt.AlignCenter, self.btn_text)
        
        painter.end()


class Ui_camera(object):
    def setupUi(self, camera):
        camera.setObjectName("camera")
        camera.resize(240, 320)
        camera.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0a1a0a, stop:0.5 #153015, stop:1 #0a1a0a);
        """)
        
        self.verticalLayout = QtWidgets.QVBoxLayout(camera)
        self.verticalLayout.setContentsMargins(6, 6, 6, 6)
        self.verticalLayout.setSpacing(4)
        
        # 顶部导航栏
        self.frame_header = QtWidgets.QFrame(camera)
        self.frame_header.setFixedHeight(28)
        self.frame_header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #43e97b, stop:1 #38f9d7);
            border-radius: 8px;
        """)
        self.header_layout = QtWidgets.QHBoxLayout(self.frame_header)
        self.header_layout.setContentsMargins(8, 2, 8, 2)
        
        self.label_back = QtWidgets.QLabel("<")
        self.label_back.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background: transparent;")
        self.header_layout.addWidget(self.label_back)
        
        self.label_title = QtWidgets.QLabel("相机")
        self.label_title.setStyleSheet("color: white; font-weight: bold; font-size: 14px; background: transparent;")
        self.label_title.setAlignment(QtCore.Qt.AlignCenter)
        self.header_layout.addWidget(self.label_title, 1)
        
        self.label_home = QtWidgets.QLabel("H")
        self.label_home.setStyleSheet("color: white; font-size: 12px; font-weight: bold; background: transparent;")
        self.header_layout.addWidget(self.label_home)
        
        self.verticalLayout.addWidget(self.frame_header)
        
        # 相机预览区域（放大）
        self.label = QtWidgets.QLabel(camera)
        self.label.setMinimumHeight(180)
        self.label.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a1a1a, stop:1 #2d2d2d);
            color: rgba(255,255,255,0.5);
            font-weight: bold;
            font-size: 13px;
            border-radius: 10px;
            border: 2px solid rgba(67, 233, 123, 0.4);
        """)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setText("相机预览")
        self.verticalLayout.addWidget(self.label, 1)
        
        # 控制按钮区域
        self.frame_controls = QtWidgets.QFrame(camera)
        self.frame_controls.setFixedHeight(50)
        self.controls_layout = QtWidgets.QHBoxLayout(self.frame_controls)
        self.controls_layout.setContentsMargins(4, 4, 4, 4)
        self.controls_layout.setSpacing(6)
        
        # 拍照按钮
        self.pushButton_camera = IconButton("camera", "拍照")
        self.pushButton_camera.setFixedSize(70, 42)
        self.pushButton_camera.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #43e97b, stop:1 #38f9d7);
                border: none;
                border-radius: 8px;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2dd167, stop:1 #28d4bb);
            }
        """)
        self.controls_layout.addWidget(self.pushButton_camera)
        
        # 录像按钮
        self.pushButton_video = IconButton("video", "录像")
        self.pushButton_video.setFixedSize(70, 42)
        self.pushButton_video.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff6b6b, stop:1 #ff8e53);
                border: none;
                border-radius: 8px;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff4c4c, stop:1 #ff6b3d);
            }
        """)
        self.controls_layout.addWidget(self.pushButton_video)
        
        # 图片按钮
        self.pushButton_picture = IconButton("gallery", "相册")
        self.pushButton_picture.setFixedSize(70, 42)
        self.pushButton_picture.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #4facfe, stop:1 #00f2fe);
                border: none;
                border-radius: 8px;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2d8ee6, stop:1 #00c0e6);
            }
        """)
        self.controls_layout.addWidget(self.pushButton_picture)
        
        self.verticalLayout.addWidget(self.frame_controls)
        
        # 底部提示
        self.label_hint = QtWidgets.QLabel("<< >> 选择  O 执行  HOME 返回")
        self.label_hint.setFixedHeight(18)
        self.label_hint.setStyleSheet("""
            color: rgba(255,255,255,0.4);
            font-size: 9px;
            background: rgba(0,0,0,0.2);
            border-radius: 4px;
        """)
        self.label_hint.setAlignment(QtCore.Qt.AlignCenter)
        self.verticalLayout.addWidget(self.label_hint)

        self.retranslateUi(camera)
        QtCore.QMetaObject.connectSlotsByName(camera)

    def retranslateUi(self, camera):
        camera.setWindowTitle("相机")
