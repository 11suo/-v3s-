# Camera_page.py - 相机页面
import os
import sys
import time
import threading
from PyQt5.QtWidgets import QWidget, QLabel
from PyQt5.QtCore import pyqtSignal, QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap

try:
    import cv2
    CV2_AVAILABLE = True
except:
    CV2_AVAILABLE = False
    cv2 = None

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ui.Ui_Camera import Ui_camera


class CameraPage(QWidget):
    """相机页面"""
    main_page = pyqtSignal()
    photo_taken = pyqtSignal(str)
    video_recorded = pyqtSignal(str)
    show_picture_page = pyqtSignal()
    _notify = pyqtSignal(str)
    _update_frame = pyqtSignal(object)

    def __init__(self, parent=None):
        super(CameraPage, self).__init__(parent)
        self.ui = Ui_camera()
        self.ui.setupUi(self)
        self.setFixedSize(240, 320)

        self.cap = None
        self.camera_ok = False
        self.current_frame = None
        
        # 录像参数
        self.target_fps = 6
        
        self.is_recording = False
        self.video_writer = None
        self.recording_file = ""
        self.frame_count = 0
        self.record_start_time = 0
        self.writer_lock = threading.Lock()  # 保护 video_writer
        self.saving = False  # 是否正在保存
        
        # 采集线程
        self.capture_thread = None
        self.stop_capture = False

        # 预览尺寸
        self.preview_w = 200
        self.preview_h = 150

        # 路径
        self.photo_path = "/v3s_py_project/images"
        self.video_path = "/v3s_py_project/video"
        
        if not os.path.exists("/v3s_py_project"):
            root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.photo_path = os.path.join(root, "images")
            self.video_path = os.path.join(root, "video")
        
        os.makedirs(self.photo_path, exist_ok=True)
        os.makedirs(self.video_path, exist_ok=True)

        # 按钮
        self.current_index = 0
        self.buttons = [self.ui.pushButton_camera, self.ui.pushButton_video, self.ui.pushButton_picture]
        self.original_styles = [btn.styleSheet() for btn in self.buttons]

        # 提示
        self.floating_label = QLabel(self)
        self.floating_label.setAlignment(Qt.AlignCenter)
        self.floating_label.setStyleSheet("background:rgba(0,0,0,180);color:white;font-size:12px;border-radius:6px;padding:6px 10px;")
        self.floating_label.hide()

        self.ui.pushButton_camera.clicked.connect(self.take_photo)
        self.ui.pushButton_video.clicked.connect(self.toggle_record)
        self.ui.pushButton_picture.clicked.connect(lambda: self.show_picture_page.emit())
        self._notify.connect(self._show_msg)
        self._update_frame.connect(self._on_frame_update)

        self.highlight_button(0)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(300, self.start_camera)

    def hideEvent(self, event):
        super().hideEvent(event)
        self.stop_camera()

    def start_camera(self):
        """启动相机和采集线程"""
        if not CV2_AVAILABLE:
            self.ui.label.setText("无OpenCV")
            return
        
        try:
            self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(0)
            
            if not self.cap.isOpened():
                self.ui.label.setText("相机打开失败")
                return
            
            # 尝试使用 MJPEG/JPEG 格式（压缩格式，帧率更高）
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))
            
            # CSI 驱动只支持 800x600
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 800)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            ret, _ = self.cap.read()
            if not ret:
                self.ui.label.setText("读取失败")
                self.cap.release()
                self.cap = None
                return
            
            # 打印实际使用的格式
            fourcc = int(self.cap.get(cv2.CAP_PROP_FOURCC))
            fourcc_str = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
            w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            print(f"相机格式: {fourcc_str}, 分辨率: {w}x{h}, FPS: {fps}")
            
            self.camera_ok = True
            self.stop_capture = False
            
            # 启动采集线程
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            
        except Exception as e:
            self.ui.label.setText("错误")
            print(f"相机错误: {e}")

    def stop_camera(self):
        """停止相机"""
        self.stop_capture = True
        
        if self.is_recording:
            self._stop_recording_now()
        
        # 等待线程结束
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
            self.capture_thread = None
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.camera_ok = False
        self.current_frame = None

    def _capture_loop(self):
        """采集线程"""
        last_preview_time = 0
        preview_interval = 0.1
        
        while not self.stop_capture and self.cap and self.camera_ok:
            try:
                ret, frame = self.cap.read()
                if not ret or frame is None:
                    time.sleep(0.02)
                    continue
                
                current_time = time.time()
                frame = cv2.flip(frame, -1)
                
                # 始终保存当前帧用于拍照
                self.current_frame = frame.copy()
                
                # 录像 - 使用锁保护
                with self.writer_lock:
                    if self.is_recording and self.video_writer is not None:
                        try:
                            small_rec = cv2.resize(frame, (320, 240))
                            self.video_writer.write(small_rec)
                            self.frame_count += 1
                        except Exception as e:
                            print(f"写入帧错误: {e}")
                
                # 预览
                if current_time - last_preview_time >= preview_interval:
                    small = cv2.resize(frame, (self.preview_w, self.preview_h))
                    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                    self._update_frame.emit(rgb.copy())
                    last_preview_time = current_time
                
            except Exception as e:
                print(f"采集错误: {e}")
                time.sleep(0.05)

    def _on_frame_update(self, rgb):
        """更新预览（主线程）"""
        try:
            h, w = rgb.shape[:2]
            qimg = QImage(rgb.data, w, h, w * 3, QImage.Format_RGB888)
            self.ui.label.setPixmap(QPixmap.fromImage(qimg))
        except:
            pass

    def highlight_button(self, index):
        for i, btn in enumerate(self.buttons):
            btn.setStyleSheet(self.original_styles[i])
        if 0 <= index < len(self.buttons):
            self.buttons[index].setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #f39c12,stop:1 #e67e22);color:white;border:2px solid #fff;border-radius:10px;")
            self.current_index = index

    def _show_msg(self, msg):
        self.floating_label.setText(msg)
        self.floating_label.adjustSize()
        self.floating_label.move((self.width()-self.floating_label.width())//2, self.height()//3)
        self.floating_label.show()
        self.floating_label.raise_()
        QTimer.singleShot(1500, self.floating_label.hide)

    def take_photo(self):
        """拍照"""
        if self.is_recording:
            self._notify.emit("录像中")
            return
            
        if not self.camera_ok or self.current_frame is None:
            self._notify.emit("相机未就绪")
            print(f"拍照失败: camera_ok={self.camera_ok}, frame={self.current_frame is not None}")
            return
        
        frame = self.current_frame.copy()
        
        # 确保目录存在
        try:
            os.makedirs(self.photo_path, exist_ok=True)
        except Exception as e:
            print(f"创建目录失败: {e}")
        
        path = os.path.join(self.photo_path, f"photo_{time.strftime('%Y%m%d_%H%M%S')}.jpg")
        
        self._notify.emit("保存中...")
        print(f"拍照保存到: {path}, 帧大小: {frame.shape}")
        
        def save():
            try:
                # 检查帧数据
                if frame is None or frame.size == 0:
                    print("帧数据无效")
                    self._notify.emit("拍照失败")
                    return
                
                # 尝试保存
                ok = cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                print(f"cv2.imwrite 返回: {ok}")
                
                # 强制同步文件系统
                try:
                    os.sync()
                except:
                    pass
                
                if ok and os.path.exists(path):
                    size = os.path.getsize(path)
                    print(f"照片已保存: {path}, 大小: {size} bytes")
                    if size > 0:
                        self._notify.emit("已保存")
                        self.photo_taken.emit(path)
                    else:
                        print("文件大小为0")
                        self._notify.emit("保存失败")
                else:
                    print(f"保存失败: ok={ok}, exists={os.path.exists(path)}")
                    self._notify.emit("保存失败")
            except Exception as e:
                print(f"保存异常: {e}")
                import traceback
                traceback.print_exc()
                self._notify.emit("保存失败")
        
        threading.Thread(target=save, daemon=True).start()

    def toggle_record(self):
        """切换录像"""
        if not self.camera_ok:
            self._notify.emit("相机未就绪")
            return
        
        if not self.is_recording:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self):
        """开始录像"""
        # 等待上一次保存完成
        if self.saving:
            self._notify.emit("请稍候...")
            return
        
        self.recording_file = os.path.join(self.video_path, f"video_{time.strftime('%Y%m%d_%H%M%S')}.avi")
        print(f"准备录像到: {self.recording_file}")
        
        with self.writer_lock:
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            self.video_writer = cv2.VideoWriter(self.recording_file, fourcc, self.target_fps, (320, 240))
            
            if not self.video_writer.isOpened():
                print(f"VideoWriter 打开失败")
                self._notify.emit("录像失败")
                self.video_writer = None
                return
            
            self.is_recording = True
            self.frame_count = 0
            self.record_start_time = time.time()
        
        self.ui.pushButton_video.setText("停止")
        self._notify.emit("录像中")
        print(f"开始录像: {self.recording_file}")

    def _stop_recording(self):
        """停止录像"""
        self._stop_recording_now()

    def _stop_recording_now(self):
        """立即停止录像"""
        # 先停止录像标志
        self.is_recording = False
        self.ui.pushButton_video.setText("录像")
        
        # 使用锁安全地获取并清空 writer
        with self.writer_lock:
            writer = self.video_writer
            self.video_writer = None
        
        if writer is None:
            return
        
        path = self.recording_file
        count = self.frame_count
        start_time = self.record_start_time
        self.record_start_time = 0
        
        # 同步释放，确保文件写入完成
        self.saving = True
        self._notify.emit("保存中...")
        
        def finish():
            try:
                duration = time.time() - start_time if start_time > 0 else 0
                actual_fps = count / duration if duration > 0 else 0
                
                writer.release()
                
                # 等待文件系统同步
                time.sleep(0.3)
                
                print(f"录像结束: {count}帧, {duration:.1f}秒, {actual_fps:.1f}fps")
                
                if os.path.exists(path) and os.path.getsize(path) > 1000:
                    self._notify.emit("已保存")
                    self.video_recorded.emit(path)
                else:
                    self._notify.emit("保存失败")
            except Exception as e:
                print(f"保存错误: {e}")
                self._notify.emit("保存失败")
            finally:
                self.saving = False
        
        threading.Thread(target=finish, daemon=True).start()

    def handle_key(self, key):
        if key == "prev":
            self.highlight_button((self.current_index - 1) % 3)
        elif key == "next":
            self.highlight_button((self.current_index + 1) % 3)
        elif key == "enter":
            [self.take_photo, self.toggle_record, lambda: self.show_picture_page.emit()][self.current_index]()

    def cleanup(self):
        self.stop_camera()

    def closeEvent(self, event):
        self.cleanup()
        event.accept()
