# -*- coding: utf-8 -*-
# 音乐页面UI - 二级页面
from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_music(object):
    def setupUi(self, music):
        music.setObjectName("music")
        music.resize(240, 320)
        music.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0c1929, stop:0.5 #1a3a5c, stop:1 #0d2137);
        """)
        
        self.verticalLayout = QtWidgets.QVBoxLayout(music)
        self.verticalLayout.setContentsMargins(8, 8, 8, 8)
        self.verticalLayout.setSpacing(5)
        
        # 顶部导航栏
        self.frame_header = QtWidgets.QFrame(music)
        self.frame_header.setFixedHeight(40)
        self.frame_header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #4facfe, stop:1 #00f2fe);
            border-radius: 10px;
        """)
        self.header_layout = QtWidgets.QHBoxLayout(self.frame_header)
        self.header_layout.setContentsMargins(10, 5, 10, 5)
        
        self.label_back = QtWidgets.QLabel("◀")
        self.label_back.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        self.header_layout.addWidget(self.label_back)
        
        self.label_title = QtWidgets.QLabel("🎵 音乐播放器")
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
        
        # 正在播放区域
        self.frame_now_playing = QtWidgets.QFrame(music)
        self.frame_now_playing.setFixedHeight(55)
        self.frame_now_playing.setStyleSheet("""
            background: rgba(79, 172, 254, 0.15);
            border-radius: 10px;
            border: 1px solid rgba(79, 172, 254, 0.3);
        """)
        self.now_playing_layout = QtWidgets.QVBoxLayout(self.frame_now_playing)
        self.now_playing_layout.setContentsMargins(10, 8, 10, 8)
        self.now_playing_layout.setSpacing(2)
        
        self.label_now_playing = QtWidgets.QLabel("正在播放")
        self.label_now_playing.setStyleSheet("""
            color: rgba(255,255,255,0.5);
            font-size: 9px;
            background: transparent;
        """)
        self.now_playing_layout.addWidget(self.label_now_playing)
        
        self.label_song_name = QtWidgets.QLabel("选择歌曲开始播放...")
        self.label_song_name.setStyleSheet("""
            color: white;
            font-size: 12px;
            font-weight: bold;
            background: transparent;
        """)
        self.now_playing_layout.addWidget(self.label_song_name)
        
        self.verticalLayout.addWidget(self.frame_now_playing)
        
        # 音乐列表
        self.listWidget = QtWidgets.QListWidget(music)
        self.listWidget.setStyleSheet("""
            QListWidget {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(79, 172, 254, 0.2);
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
                    stop:0 #4facfe, stop:1 #00f2fe);
                color: white;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background: rgba(79, 172, 254, 0.2);
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255,255,255,0.05);
                width: 5px;
                border-radius: 2px;
            }
            QScrollBar::handle:vertical {
                background: #4facfe;
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        self.verticalLayout.addWidget(self.listWidget, 1)
        
        # 控制按钮
        self.frame_controls = QtWidgets.QFrame(music)
        self.frame_controls.setFixedHeight(50)
        self.controls_layout = QtWidgets.QHBoxLayout(self.frame_controls)
        self.controls_layout.setContentsMargins(20, 5, 20, 5)
        
        self.pushButton_start = QtWidgets.QPushButton("▶ 播放")
        self.pushButton_start.setFixedSize(100, 40)
        self.pushButton_start.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #4facfe, stop:1 #00f2fe);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2d8ee6, stop:1 #00c0e6);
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

        self.retranslateUi(music)
        QtCore.QMetaObject.connectSlotsByName(music)

    def retranslateUi(self, music):
        _translate = QtCore.QCoreApplication.translate
        music.setWindowTitle(_translate("music", "音乐播放"))
