# main.py - V3S多媒体中心（立体旋转切换版本）
import sys
import os
import atexit
import signal

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import Qt

try:
    from PageManager import PageManager
except ImportError as e:
    print(f"导入错误: {e}")
    from src.PageManager import PageManager


# 全局主窗口引用，用于信号处理
_main_window = None


def cleanup_processes():
    """清理所有可能残留的子进程"""
    try:
        os.system("killall -9 ffmpeg 2>/dev/null")
        os.system("killall -9 aplay 2>/dev/null")
        os.system("killall -9 mplayer 2>/dev/null")
    except:
        pass


def signal_handler(signum, frame):
    """处理终止信号"""
    print(f"收到信号 {signum}，正在清理...")
    global _main_window
    if _main_window and hasattr(_main_window, 'page_manager'):
        _main_window.page_manager._stop_all_media()
    cleanup_processes()
    sys.exit(0)


class MainWindow(QMainWindow):
    """主窗口 - 立体旋转切换UI"""
    def __init__(self):
        super().__init__()
        print("=== 初始化主窗口 ===")

        # 设置窗口属性 - 全志V3s 240x320分辨率
        self.setWindowTitle("V3S多媒体应用")
        self.setGeometry(0, 0, 240, 320)
        self.setFixedSize(240, 320)

        # 设置窗口背景色
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a1a2e, stop:0.5 #16213e, stop:1 #0f3460);
        """)

        # 设置全屏显示
        self.showFullScreen()

        # 设置窗口标志 - 无边框
        self.setWindowFlags(Qt.FramelessWindowHint)

        self.show()
        print("主窗口显示完成")

        # 实例化页面管理器
        self.page_manager = PageManager(parent=self)
        self.page_manager.show_mymain_page()

    def closeEvent(self, event):
        """窗口关闭时清理"""
        print("正在关闭程序...")
        if hasattr(self, 'page_manager'):
            self.page_manager._stop_all_media()
        cleanup_processes()
        event.accept()


def main():
    global _main_window
    
    # 注册退出清理
    atexit.register(cleanup_processes)
    
    # 注册信号处理
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    app = QApplication(sys.argv)
    app.setApplicationName("V3S多媒体应用")
    app.setApplicationVersion("2.0.0")

    # 设置全局字体
    app.setStyleSheet("""
        * {
            font-family: "Microsoft YaHei", "SimHei", "WenQuanYi Micro Hei", sans-serif;
        }
    """)

    try:
        _main_window = MainWindow()
        ret = app.exec_()
        
        # 程序正常退出时清理
        if _main_window and hasattr(_main_window, 'page_manager'):
            _main_window.page_manager._stop_all_media()
        cleanup_processes()
        return ret
    except Exception as e:
        print(f"应用程序启动错误: {e}")
        import traceback
        traceback.print_exc()
        cleanup_processes()
        return 1


if __name__ == '__main__':
    sys.exit(main())
