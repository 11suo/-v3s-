# -*- coding: utf-8 -*-
# 图片页面UI - 二级页面
from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_picture(object):
    def setupUi(self, picture):
        picture.setObjectName("picture")
        picture.resize(240, 320)
        picture.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a0a1a, stop:0.5 #2d152d, stop:1 #1a0a1a);
        """)
        
        self.verticalLayout = QtWidgets.QVBoxLayout(picture)
        self.verticalLayout.setContentsMargins(8, 8, 8, 8)
        self.verticalLayout.setSpacing(5)
        
        # 顶部导航栏
        self.frame_header = QtWidgets.QFrame(picture)
        self.frame_header.setFixedHeight(40)
        self.frame_header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #fa709a, stop:1 #fee140);
            border-radius: 10px;
        """)
        self.header_layout = QtWidgets.QHBoxLayout(self.frame_header)
        self.header_layout.setContentsMargins(10, 5, 10, 5)
        
        self.label_back = QtWidgets.QLabel("◀")
        self.label_back.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        self.header_layout.addWidget(self.label_back)
        
        self.label_title = QtWidgets.QLabel("🖼️ 图片浏览器")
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
        self.frame_preview = QtWidgets.QFrame(picture)
        self.frame_preview.setFixedHeight(55)
        self.frame_preview.setStyleSheet("""
            background: rgba(250, 112, 154, 0.15);
            border-radius: 10px;
            border: 1px solid rgba(250, 112, 154, 0.3);
        """)
        self.preview_layout = QtWidgets.QVBoxLayout(self.frame_preview)
        self.preview_layout.setContentsMargins(10, 8, 10, 8)
        self.preview_layout.setSpacing(2)
        
        self.label_current = QtWidgets.QLabel("当前选择")
        self.label_current.setStyleSheet("""
            color: rgba(255,255,255,0.5);
            font-size: 9px;
            background: transparent;
        """)
        self.preview_layout.addWidget(self.label_current)
        
        self.label_picture_name = QtWidgets.QLabel("选择图片查看...")
        self.label_picture_name.setStyleSheet("""
            color: white;
            font-size: 12px;
            font-weight: bold;
            background: transparent;
        """)
        self.preview_layout.addWidget(self.label_picture_name)
        
        self.verticalLayout.addWidget(self.frame_preview)
        
        # 图片列表
        self.listWidget = QtWidgets.QListWidget(picture)
        self.listWidget.setStyleSheet("""
            QListWidget {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(250, 112, 154, 0.2);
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
                    stop:0 #fa709a, stop:1 #fee140);
                color: white;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background: rgba(250, 112, 154, 0.2);
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255,255,255,0.05);
                width: 5px;
                border-radius: 2px;
            }
            QScrollBar::handle:vertical {
                background: #fa709a;
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        self.verticalLayout.addWidget(self.listWidget, 1)
        
        # 底部提示
        self.label_hint = QtWidgets.QLabel("▲▼选择 | ●显示 | HOME返回")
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

        self.retranslateUi(picture)
        QtCore.QMetaObject.connectSlotsByName(picture)

    def retranslateUi(self, picture):
        _translate = QtCore.QCoreApplication.translate
        picture.setWindowTitle(_translate("picture", "图片浏览"))
