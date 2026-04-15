import struct
import select
import os
from PyQt5.QtCore import Qt, QTimer

class KeyMonitor:
    """全志V3S芯片按键监控类"""
    def __init__(self, device="/dev/input/event0"):
        """初始化按键监控器"""
        self.device = device
        self.fd = None
        # 按键映射表，根据设备树配置
        self.key_map = {
            115: "up",      # KEY_VOLUMEUP (Volume Up)
            114: "down",    # KEY_VOLUMEDOWN (Volume Down)
            353: "select",  # KEY_SELECT (Select)
            352: "ok"        # KEY_OK (Start)
        }
        # 功能映射，将按键映射到应用功能
        self.function_map = {
            "up": "prev",    # 上一个
            "down": "next",  # 下一个
            "select": "enter",  # 选择
            "ok": "enter"     # 确认
        }
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_keys)
        self.callback = None
        
    def start(self, callback):
        """启动按键监控"""
        try:
            self.callback = callback
            # 尝试获取O_NONBLOCK常量，兼容Windows和Linux
            try:
                O_NONBLOCK = os.O_NONBLOCK
            except AttributeError:
                # Windows系统没有O_NONBLOCK，使用普通读取模式
                O_NONBLOCK = 0
            
            self.fd = os.open(self.device, os.O_RDONLY | O_NONBLOCK)
            self.timer.start(50)  # 每50ms检查一次
            print("按键监控已启动")
        except Exception as e:
            print(f"无法打开按键设备: {str(e)}")
            print("注意: 在Windows开发环境中，按键监控可能无法正常工作，这是正常现象。")
            print("在V3S设备上运行时，按键监控应该能够正常工作。")
            
    def stop(self):
        """停止按键监控"""
        try:
            self.timer.stop()
            if self.fd:
                os.close(self.fd)
                self.fd = None
            print("按键监控已停止")
        except Exception as e:
            print(f"停止按键监控错误: {str(e)}")
              
    def check_keys(self):
        """检查按键事件"""
        try:
            if not self.fd:
                return
                
            # 事件结构: long, long, unsigned short, unsigned short, unsigned int
            event_format = 'llHHI'
            event_size = struct.calcsize(event_format)
            
            # 检查是否有数据可读
            r, _, _ = select.select([self.fd], [], [], 0)
            if not r:
                return
                
            # 读取所有可用事件
            while True:
                try:
                    data = os.read(self.fd, event_size)
                    if not data:
                        break
                        
                    # 解析事件
                    (tv_sec, tv_usec, evtype, code, value) = struct.unpack(event_format, data)
                    
                    # 只处理按键事件 (EV_KEY=1) 和按下事件 (value=1)
                    if evtype == 0x01 and value == 1:
                        key_name = self.key_map.get(code, f"key_{code}")
                        func_name = self.function_map.get(key_name, key_name)
                        print(f"按键按下: {key_name} -> 功能: {func_name}")
                        if self.callback:
                            try:
                                self.callback(func_name)
                            except Exception as callback_error:
                                print(f"回调函数错误: {str(callback_error)}")
                except BlockingIOError:
                    break  # 没有更多数据
                except Exception as read_error:
                    print(f"读取事件错误: {str(read_error)}")
                    break
                        
        except BlockingIOError:
            pass  # 没有数据
        except Exception as e:
            print(f"读取按键错误: {str(e)}")
            # 尝试重新打开设备
            try:
                self.stop()
                self.start(self.callback)
            except Exception as restart_error:
                print(f"重新启动按键监控失败: {str(restart_error)}")

    def __del__(self):
        """析构函数，确保资源被释放"""
        self.stop()
