# -*- coding: utf-8 -*-
# Form implementation generated from reading ui file 'MyMain.ui'
from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_mymain(object):
    def setupUi(self, mymain):
        mymain.setObjectName("mymain")
        mymain.resize(240, 320)
        mymain.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:0, y2:1,\n"
"    stop:0 #1a1a2e, stop:0.5 #16213e, stop:1 #0f3460);")
        self.verticalLayout = QtWidgets.QVBoxLayout(mymain)
        self.verticalLayout.setContentsMargins(12, 15, 12, 10)
        self.verticalLayout.setSpacing(8)
        self.verticalLayout.setObjectName("verticalLayout")
        
        self.label_title = QtWidgets.QLabel(mymain)
        self.label_title.setMinimumSize(QtCore.QSize(216, 55))
        self.label_title.setMaximumSize(QtCore.QSize(216, 55))
        self.label_title.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"    stop:0 #667eea, stop:0.5 #764ba2, stop:1 #f093fb);\n"
"color: white;\n"
"font-weight: bold;\n"
"font-size: 20px;\n"
"font-family: \"Microsoft YaHei\", \"SimHei\", sans-serif;\n"
"padding: 12px 8px;\n"
"border-radius: 15px;\n"
"border: 2px solid rgba(255,255,255,0.2);")
        self.label_title.setAlignment(QtCore.Qt.AlignCenter)
        self.label_title.setObjectName("label_title")
        self.verticalLayout.addWidget(self.label_title)
        
        spacerItem = QtWidgets.QSpacerItem(20, 10, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)
        self.verticalLayout.addItem(spacerItem)
        
        self.gridLayout = QtWidgets.QGridLayout()
        self.gridLayout.setSpacing(12)
        self.gridLayout.setObjectName("gridLayout")
        
        self.pushButton_music = QtWidgets.QPushButton(mymain)
        self.pushButton_music.setMinimumSize(QtCore.QSize(100, 75))
        self.pushButton_music.setMaximumSize(QtCore.QSize(100, 75))
        self.pushButton_music.setStyleSheet("QPushButton {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #4facfe, stop:1 #00f2fe);\n"
"    color: white;\n"
"    border: none;\n"
"    border-radius: 15px;\n"
"    font-weight: bold;\n"
"    font-size: 16px;\n"
"    font-family: \"Microsoft YaHei\", \"SimHei\", sans-serif;\n"
"    padding-top: 8px;\n"
"}\n"
"QPushButton:pressed {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #2d8ee6, stop:1 #00c0e6);\n"
"    border: 3px solid #fff;\n"
"}")
        self.pushButton_music.setObjectName("pushButton_music")
        self.gridLayout.addWidget(self.pushButton_music, 0, 0, 1, 1)
        
        self.pushButton_video = QtWidgets.QPushButton(mymain)
        self.pushButton_video.setMinimumSize(QtCore.QSize(100, 75))
        self.pushButton_video.setMaximumSize(QtCore.QSize(100, 75))
        self.pushButton_video.setStyleSheet("QPushButton {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #ff6b6b, stop:1 #ff8e53);\n"
"    color: white;\n"
"    border: none;\n"
"    border-radius: 15px;\n"
"    font-weight: bold;\n"
"    font-size: 16px;\n"
"    font-family: \"Microsoft YaHei\", \"SimHei\", sans-serif;\n"
"    padding-top: 8px;\n"
"}\n"
"QPushButton:pressed {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #ff4c4c, stop:1 #ff6b3d);\n"
"    border: 3px solid #fff;\n"
"}")
        self.pushButton_video.setObjectName("pushButton_video")
        self.gridLayout.addWidget(self.pushButton_video, 0, 1, 1, 1)
        
        self.pushButton_camera = QtWidgets.QPushButton(mymain)
        self.pushButton_camera.setMinimumSize(QtCore.QSize(100, 75))
        self.pushButton_camera.setMaximumSize(QtCore.QSize(100, 75))
        self.pushButton_camera.setStyleSheet("QPushButton {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #43e97b, stop:1 #38f9d7);\n"
"    color: white;\n"
"    border: none;\n"
"    border-radius: 15px;\n"
"    font-weight: bold;\n"
"    font-size: 16px;\n"
"    font-family: \"Microsoft YaHei\", \"SimHei\", sans-serif;\n"
"    padding-top: 8px;\n"
"}\n"
"QPushButton:pressed {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #2dd167, stop:1 #28d4bb);\n"
"    border: 3px solid #fff;\n"
"}")
        self.pushButton_camera.setObjectName("pushButton_camera")
        self.gridLayout.addWidget(self.pushButton_camera, 1, 0, 1, 1)
        
        self.pushButton_picture = QtWidgets.QPushButton(mymain)
        self.pushButton_picture.setMinimumSize(QtCore.QSize(100, 75))
        self.pushButton_picture.setMaximumSize(QtCore.QSize(100, 75))
        self.pushButton_picture.setStyleSheet("QPushButton {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #fa709a, stop:1 #fee140);\n"
"    color: white;\n"
"    border: none;\n"
"    border-radius: 15px;\n"
"    font-weight: bold;\n"
"    font-size: 16px;\n"
"    font-family: \"Microsoft YaHei\", \"SimHei\", sans-serif;\n"
"    padding-top: 8px;\n"
"}\n"
"QPushButton:pressed {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,\n"
"        stop:0 #f64d86, stop:1 #fdd835);\n"
"    border: 3px solid #fff;\n"
"}")
        self.pushButton_picture.setObjectName("pushButton_picture")
        self.gridLayout.addWidget(self.pushButton_picture, 1, 1, 1, 1)
        
        self.verticalLayout.addLayout(self.gridLayout)
        
        spacerItem1 = QtWidgets.QSpacerItem(20, 15, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)
        self.verticalLayout.addItem(spacerItem1)
        
        # 页面指示器
        self.frame_indicator = QtWidgets.QFrame(mymain)
        self.frame_indicator.setMinimumSize(QtCore.QSize(216, 35))
        self.frame_indicator.setMaximumSize(QtCore.QSize(216, 35))
        self.frame_indicator.setStyleSheet("background: rgba(255,255,255,0.1);\nborder-radius: 12px;")
        self.horizontalLayout_indicator = QtWidgets.QHBoxLayout(self.frame_indicator)
        self.horizontalLayout_indicator.setContentsMargins(15, 5, 15, 5)
        self.horizontalLayout_indicator.setSpacing(8)
        
        self.label_dot1 = QtWidgets.QLabel(self.frame_indicator)
        self.label_dot1.setMinimumSize(QtCore.QSize(12, 12))
        self.label_dot1.setMaximumSize(QtCore.QSize(12, 12))
        self.label_dot1.setStyleSheet("background: #667eea;\nborder-radius: 6px;\nborder: 2px solid white;")
        self.label_dot1.setText("")
        self.horizontalLayout_indicator.addWidget(self.label_dot1)
        
        self.label_dot2 = QtWidgets.QLabel(self.frame_indicator)
        self.label_dot2.setMinimumSize(QtCore.QSize(10, 10))
        self.label_dot2.setMaximumSize(QtCore.QSize(10, 10))
        self.label_dot2.setStyleSheet("background: rgba(255,255,255,0.4);\nborder-radius: 5px;")
        self.label_dot2.setText("")
        self.horizontalLayout_indicator.addWidget(self.label_dot2)
        
        self.label_dot3 = QtWidgets.QLabel(self.frame_indicator)
        self.label_dot3.setMinimumSize(QtCore.QSize(10, 10))
        self.label_dot3.setMaximumSize(QtCore.QSize(10, 10))
        self.label_dot3.setStyleSheet("background: rgba(255,255,255,0.4);\nborder-radius: 5px;")
        self.label_dot3.setText("")
        self.horizontalLayout_indicator.addWidget(self.label_dot3)
        
        self.label_dot4 = QtWidgets.QLabel(self.frame_indicator)
        self.label_dot4.setMinimumSize(QtCore.QSize(10, 10))
        self.label_dot4.setMaximumSize(QtCore.QSize(10, 10))
        self.label_dot4.setStyleSheet("background: rgba(255,255,255,0.4);\nborder-radius: 5px;")
        self.label_dot4.setText("")
        self.horizontalLayout_indicator.addWidget(self.label_dot4)
        
        self.label_dot5 = QtWidgets.QLabel(self.frame_indicator)
        self.label_dot5.setMinimumSize(QtCore.QSize(10, 10))
        self.label_dot5.setMaximumSize(QtCore.QSize(10, 10))
        self.label_dot5.setStyleSheet("background: rgba(255,255,255,0.4);\nborder-radius: 5px;")
        self.label_dot5.setText("")
        self.horizontalLayout_indicator.addWidget(self.label_dot5)
        
        self.verticalLayout.addWidget(self.frame_indicator)
        
        spacerItem2 = QtWidgets.QSpacerItem(20, 10, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)
        self.verticalLayout.addItem(spacerItem2)
        
        self.label_hint = QtWidgets.QLabel(mymain)
        self.label_hint.setMinimumSize(QtCore.QSize(216, 28))
        self.label_hint.setMaximumSize(QtCore.QSize(216, 28))
        self.label_hint.setStyleSheet("color: rgba(255,255,255,0.7);\n"
"font-size: 10px;\n"
"font-family: \"Microsoft YaHei\", \"SimHei\", sans-serif;\n"
"background: rgba(0,0,0,0.2);\n"
"border-radius: 8px;\n"
"padding: 4px;")
        self.label_hint.setAlignment(QtCore.Qt.AlignCenter)
        self.label_hint.setObjectName("label_hint")
        self.verticalLayout.addWidget(self.label_hint)

        self.retranslateUi(mymain)
        QtCore.QMetaObject.connectSlotsByName(mymain)

    def retranslateUi(self, mymain):
        _translate = QtCore.QCoreApplication.translate
        mymain.setWindowTitle(_translate("mymain", "V3S多媒体中心"))
        self.label_title.setText(_translate("mymain", "🎬 多媒体中心"))
        self.pushButton_music.setText(_translate("mymain", "🎵\n音乐"))
        self.pushButton_video.setText(_translate("mymain", "🎬\n视频"))
        self.pushButton_camera.setText(_translate("mymain", "📷\n相机"))
        self.pushButton_picture.setText(_translate("mymain", "🖼️\n图片"))
        self.label_hint.setText(_translate("mymain", "◀ PREV | NEXT ▶ | ● 确认 | ⌂ 主页"))
