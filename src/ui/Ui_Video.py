# -*- coding: utf-8 -*-
# 视频页面UI - 二级页面
from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_video(object):
    def setupUi(self, video):
        video.setObjectName("video")
        video.resize(240, 320)
        video.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a0a0a, stop:0.5 #2d1515, stop:1 #1a0a0a);
        """)
        
        self.verticalLayout = QtWidgets.QVBoxLayout(video)
        self.verticalLayout.setContentsMargins(8, 8, 8, 8)
        self.verticalLayout.setSpacing(5)
        
        # 顶部导航栏
        self.frame_header = QtWidgets.QFrame(video)
        self.frame_header.setFixedHeight(40)
        self.frame_header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #ff6b6b, stop:1 #ff8e53);
            border-radius: 10px;
        """)
        self.header_layout = QtWidgets.QHBoxLayout(self.frame_header)
        self.header_layout.setContentsMargins(10, 5, 10, 5)
        
        self.label_back = QtWidgets.QLabel("◀")
        self.label_back.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        self.header_layout.addWidget(self.label_back)
        
        self.label_title = QtWidgets.QLabel("🎬 视频播放器")
        self.label_title.setStyleSheet("""
            color: white;
            font-weight: bold;
            font-size: 15px;
            background: transparent;
        """)
        self.label_title.setAlignment(QtCore.Qt.AlignCenter)
        self.header_layout.addWidget(self.label_title, 1)
        
        self.label_home = QtWidgets.QLabel("⌂")
        self.label_home.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        self.header_layout.addWidget(self.label_home)
        
        self.verticalLayout.addWidget(self.frame_header)
        
        # 当前选择区域
        self.frame_now_playing = QtWidgets.QFrame(video)
        self.frame_now_playing.setFixedHeight(55)
        self.frame_now_playing.setStyleSheet("""
            background: rgba(255, 107, 107, 0.15);
            border-radius: 10px;
            border: 1px solid rgba(255, 107, 107, 0.3);
        """)
        self.now_playing_layout = QtWidgets.QVBoxLayout(self.frame_now_playing)
        self.now_playing_layout.setContentsMargins(10, 8, 10, 8)
        self.now_playing_layout.setSpacing(2)
        
        self.label_now_playing = QtWidgets.QLabel("当前选择")
        self.label_now_playing.setStyleSheet("""
            color: rgba(255,255,255,0.5);
            font-size: 9px;
            background: transparent;
        """)
        self.now_playing_layout.addWidget(self.label_now_playing)
        
        self.label_video_name = QtWidgets.QLabel("选择视频开始播放...")
        self.label_video_name.setStyleSheet("""
            color: white;
            font-size: 12px;
            font-weight: bold;
            background: transparent;
        """)
        self.now_playing_layout.addWidget(self.label_video_name)
        
        self.verticalLayout.addWidget(self.frame_now_playing)
        
        # 视频列表
        self.listWidget = QtWidgets.QListWidget(video)
        self.listWidget.setStyleSheet("""
            QListWidget {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(255, 107, 107, 0.2);
                border-radius: 10px;
                font-size: 11px;
                outline: none;
                padding: 3px;
            }
            QListWidget::item {
                border-bottom: 1px solid rgba(255,255,255,0.05);
                padding: 8px 6px;
                color: rgba(255,255,255,0.8);
                border-radius: 5px;
                margin: 1px;
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff6b6b, stop:1 #ff8e53);
                color: white;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background: rgba(255, 107, 107, 0.2);
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255,255,255,0.05);
                width: 5px;
                border-radius: 2px;
            }
            QScrollBar::handle:vertical {
                background: #ff6b6b;
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        self.verticalLayout.addWidget(self.listWidget, 1)
        
        # 控制按钮
        self.frame_controls = QtWidgets.QFrame(video)
        self.frame_controls.setFixedHeight(50)
        self.frame_controls.setStyleSheet("""
            background: rgba(0, 0, 0, 0.3);
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        """)
        self.controls_layout = QtWidgets.QHBoxLayout(self.frame_controls)
        self.controls_layout.setContentsMargins(20, 5, 20, 5)
        
        self.pushButton_start = QtWidgets.QPushButton("▶ 播放")
        self.pushButton_start.setFixedSize(100, 40)
        self.pushButton_start.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff6b6b, stop:1 #ff8e53);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff4c4c, stop:1 #ff6b3d);
            }
        """)
        self.controls_layout.addStretch()
        self.controls_layout.addWidget(self.pushButton_start)
        self.controls_layout.addStretch()
        
        self.verticalLayout.addWidget(self.frame_controls)
        
        # 底部提示
        self.label_hint = QtWidgets.QLabel("▲▼选择 | ●播放 | HOME返回")
        self.label_hint.setFixedHeight(20)
        self.label_hint.setStyleSheet("""
            color: rgba(255,255,255,0.4);
            font-size: 9px;
            background: rgba(0,0,0,0.2);
            border-radius: 5px;
            padding: 2px;
        """)
        self.label_hint.setAlignment(QtCore.Qt.AlignCenter)
        self.verticalLayout.addWidget(self.label_hint)

        self.retranslateUi(video)
        QtCore.QMetaObject.connectSlotsByName(video)

    def retranslateUi(self, video):
        _translate = QtCore.QCoreApplication.translate
        video.setWindowTitle(_translate("video", "视频播放"))
