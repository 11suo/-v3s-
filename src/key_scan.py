import struct
import select
import os
from PyQt5.QtCore import Qt, QTimer

class KeyMonitor:
    """按键监控类"""
    def __init__(self, device="/dev/input/event0"):
        self.device = device
        self.fd = None
        self.callback = None
        self.is_running = False

        # 按键映射表
        self.key_map = {
            115: "home",   # 后退
            114: "next",   # 前进
            0x161: "prev", # 菜单/选择键
            0x160: "enter" # 确认键
        }

        # 创建定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_keys)

        # 尝试打开设备
        self.open_device()

    def open_device(self):
        """打开输入设备"""
        try:
            if os.path.exists(self.device):
                self.fd = os.open(self.device, os.O_RDONLY | os.O_NONBLOCK)
                print(f"按键设备已打开: {self.device}")
            else:
                print(f"按键设备不存在: {self.device}")
                self.fd = None
        except Exception as e:
            print(f"打开按键设备失败: {e}")
            self.fd = None

    def start(self, callback):
        """启动按键监控"""
        try:
            self.callback = callback
            if self.fd is not None:
                self.timer.start(50)  # 每50ms检查一次
                self.is_running = True
                print("按键监控已启动")
            else:
                print("无法启动按键监控：设备未打开")
                # 可以在这里添加虚拟按键支持
                self.setup_virtual_keys()
        except Exception as e:
            print(f"启动按键监控失败: {e}")
            self.is_running = False

    def stop(self):
        """停止按键监控"""
        self.timer.stop()
        self.is_running = False
        print("按键监控已停止")

    def check_keys(self):
        """检查按键事件"""
        if self.fd is None or self.callback is None:
            return

        try:
            # 事件结构: long, long, unsigned short, unsigned short, unsigned int
            event_format = 'llHHI'
            event_size = struct.calcsize(event_format)

            # 检查是否有数据可读
            r, _, _ = select.select([self.fd], [], [], 0)
            if not r:
                return

            # 读取所有可用事件
            while True:
                data = os.read(self.fd, event_size)
                if not data:
                    break

                # 解析事件
                (tv_sec, tv_usec, evtype, code, value) = struct.unpack(event_format, data)

                # 只处理按键事件 (EV_KEY=1) 和按下事件 (value=1)
                if evtype == 0x01 and value == 1:
                    key_name = self.key_map.get(code, f"key_{code}")
                    print(f"按键按下: {key_name} (代码: {code})")
                    self.callback(key_name)

        except BlockingIOError:
            pass  # 没有数据，正常情况
        except OSError as e:
            print(f"设备读取错误，可能设备已断开: {e}")
            self.close_device()
        except Exception as e:
            print(f"读取按键时发生未知错误: {e}")

    def close_device(self):
        """关闭设备"""
        if self.fd is not None:
            try:
                os.close(self.fd)
                self.fd = None
                print("按键设备已关闭")
            except Exception as e:
                print(f"关闭按键设备时出错: {e}")

    def setup_virtual_keys(self):
        """设置虚拟按键（用于开发和测试）"""
        print("使用虚拟按键模式")
        # 这里可以添加虚拟按键的模拟功能
        # 例如通过其他方式模拟按键事件

    def cleanup(self):
        """清理资源"""
        self.stop()
        self.close_device()
        print("按键监控资源已清理")

    def __del__(self):
        """析构函数，确保资源被清理"""
        self.cleanup()
