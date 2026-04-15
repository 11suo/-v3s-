# V3S 问题排查

## 目录

1. [HOME 目录路径错误](#1-home-目录路径错误)
2. [ALSA 音频配置错误](#2-alsa-音频配置错误)
3. [OOM 内存溢出崩溃](#3-oom-内存溢出崩溃)
4. [Swap 虚拟内存配置](#4-swap-虚拟内存配置)
5. [Swap 永久挂载方案](#5-swap-永久挂载方案)
6. [摄像头配置](#6-摄像头配置)
7. [完整技术复盘](#7-完整技术复盘)

***

## 1. HOME 目录路径错误

### 错误信息

```
Failed to get the home directory, not an absolute path: root
Failed to get home directory.
```

### 原因分析

`/etc/profile` 中配置了 `export HOME=root`，这是相对路径。Linux 要求 HOME 必须是以 `/` 开头的绝对路径。

### 解决方法

```bash
vi /etc/profile
# 找到 export HOME=root，修改为：
export HOME=/root

# 保存后执行生效
source /etc/profile

# 验证
echo $HOME  # 应输出 /root
```

***

## 2. ALSA 音频配置错误

### 错误信息

```
ALSA lib conf.c:5514:(parse_args) Unknown parameter AES0
ALSA lib pcm.c:2722:(snd_pcm_open_noupdate) Unknown PCM default:{AES0 0x02...}
```

### 原因分析

全志嵌入式平台的经典问题：

- `AES0` 是 S/PDIF（数字音频）参数
- QtMultimedia 尝试以默认方式打开音频设备时，会错误传递这些数字音频参数
- V3s 使用的是模拟音频 Codec，底层 ALSA 配置无法识别这些参数

### 解决方法

创建 `/etc/asound.conf` 配置文件，强制指定默认设备为声卡 0：

```bash
vi /etc/asound.conf
```

写入以下内容：

```
pcm.!default {
    type plug
    slave.pcm "hw:0,0"
}

ctl.!default {
    type hw
    card 0
}
```

保存后重启系统。

### 配置文件损坏的处理

如果出现以下错误：

```
ALSA lib conf.c:2022:(_snd_config_load_with_include) Unexpected end of file
ALSA lib conf.c:4129:(config_file_open) /etc/asound.conf may be old or corrupted
```

说明配置文件格式错误（可能少写了大括号），需要重新覆盖写入：

```bash
echo 'pcm.!default {
    type plug
    slave.pcm "hw:0,0"
}

ctl.!default {
    type hw
    card 0
}' > /etc/asound.conf
```

### 验证音频配置

```bash
# 播放测试音频
aplay /usr/share/sounds/alsa/Front_Center.wav
```

如果没有报错且有声音输出，说明 ALSA 配置正确。

***

## 3. OOM 内存溢出崩溃

### 错误信息

```
multiqueue0:src invoked oom-killer: gfp_mask=0x100cca(GFP_HIGHUSER_MOVABLE)
Out of memory: Killed process 58 (python) total-vm:257468kB, anon-rss:38004kB
```

### 原因分析

V3s 只有 64MB 物理内存，Python/PyQt 程序占用约 38MB，导致系统空闲内存跌破 4MB，触发内核 OOM Killer 自保机制杀死 Python 进程。

关键日志解读：

- `free:907` = 约 3.6MB 空闲内存
- `min:4868` = 最低安全阈值约 4.8MB
- `anon-rss:38004kB` = Python 进程占用 38MB

### 解决方法

在 64MB 内存的 V3s 上运行 PyQt5，**必须开启 Swap 虚拟内存**。

***

## 4. Swap 虚拟内存配置

### 前置条件检查

```bash
# 查看分区情况
fdisk -l

# 典型输出：
# /dev/mmcblk0p1  FAT32  约 28GB
```

### 在 FAT32 分区创建 Swap 文件

#### 步骤 1：挂载 SD 卡分区

```bash
mount -t vfat /dev/mmcblk0p1 /mnt
```

#### 步骤 2：创建 Swap 文件（一次性操作）  

```bash
# 创建 256MB 的 Swap 文件
dd if=/dev/zero of=/mnt/swapfile bs=1M count=256
执行该指令以后需要等待 (20 - 35秒)
```

#### 步骤 3：格式化为 Swap（一次性操作）

```bash
mkswap /mnt/swapfile
```

#### 步骤 4：启用 Swap

```bash
swapon /mnt/swapfile
```

注意：FAT32 分区上可能会提示 "insecure permissions"，可以忽略。

#### 步骤 5：验证

```bash
free -m

# 正确输出应显示：
# Swap:  255  0  255
```

### Swap 文件管理

#### 查看当前 Swap

```bash
cat /proc/swaps
```

#### 删除多余的 Swap 文件

```bash
# 1. 先停用
swapoff /mnt/swapfile_old

# 2. 再删除
rm /mnt/swapfile_old
```

**警告**：绝对不能直接删除正在使用的 Swap 文件，否则系统可能崩溃。

***

## 5. Swap 永久挂载方案

### 问题说明

每次重启后需要重新执行：

- `mount` - 挂载 SD 卡
- `swapon` - 启用 Swap

而 `dd` 和 `mkswap` 只需执行一次。

### 自动挂载脚本

创建启动脚本 `/etc/init.d/S95autoswap`：

```bash
vi /etc/init.d/S95autoswap
```

写入以下内容：

```bash
#!/bin/sh
#
# S95autoswap - 自动管理 SD 卡上的 Swap 文件
#

SWAP_FILE="/mnt/swapfile"
PARTITION="/dev/mmcblk0p1"

case "$1" in
  start)
    echo "Checking Swap configuration..."

    # 1. 挂载 SD 卡 FAT32 分区
    mount -t vfat $PARTITION /mnt > /dev/null 2>&1

    # 2. 检查 Swap 文件是否存在
    if [ ! -f "$SWAP_FILE" ]; then
        echo "Swap file not found. Creating..."
        dd if=/dev/zero of=$SWAP_FILE bs=1M count=256
        mkswap $SWAP_FILE
    fi

    # 3. 启用 Swap
    swapon $SWAP_FILE
    
    if [ $? -eq 0 ]; then
        echo "Swap enabled successfully."
    else
        echo "Failed to enable Swap!"
    fi
    ;;

  stop)
    swapoff $SWAP_FILE
    umount /mnt
    ;;

  *)
    echo "Usage: $0 {start|stop}"
    exit 1
esac

exit 0
```

添加执行权限：

```bash
chmod +x /etc/init.d/S95autoswap
```

### 脚本工作流程

1. **首次启动**：检测到无 Swap 文件 → 自动创建并格式化 → 启用（启动时间会延长 5-10 秒）
2. **后续启动**：检测到已有 Swap 文件 → 直接启用（几乎无延迟）

### 为什么不用 /etc/fstab

对于嵌入式 SD 卡烧录场景，脚本方案比 fstab 更健壮：

- fstab 要求文件必须存在，否则启动可能失败
- 脚本可以判断"有就用，没有就建"

***

## 6. 摄像头配置

### 设备树修改

摄像头（OV2640）需要修改两个设备树文件：

```bash
# 文件位置
~/qzv3s/kernel/linux-5.4.31/arch/arm/boot/dts/sun8i-v3s.dtsi
~/qzv3s/kernel/linux-5.4.31/arch/arm/boot/dts/sun8i-v3s-licheepi-zero.dts
```

#### 修改 sun8i-v3s.dtsi

在 CSI 节点中添加 DMA 配置：

```c
csi1: csi@1cb4000 {
    compatible = "allwinner,sun8i-v3s-csi";
    reg = <0x01cb4000 0x1000>;
    interrupts = <GIC_SPI 84 IRQ_TYPE_LEVEL_HIGH>;
    clocks = <&ccu CLK_BUS_CSI>,<&ccu CLK_CSI1_SCLK>,<&ccu CLK_DRAM_CSI>;
    clock-names = "bus", "mod", "ram";
    resets = <&ccu RST_BUS_CSI>;
    dmas = <&dma 1>;   /* 新增：DMA 通道配置 */
    dma-names = "rx";  /* 新增：DMA 名称 */
    status = "disabled";
};
```

#### 修改 sun8i-v3s-licheepi-zero.dts

配置 I2C 和摄像头参数：

```c
&i2c1 {
    pinctrl-0 = <&i2c1_pins>;
    pinctrl-names = "default";
    status = "okay";
    ov2640: camera@30 {
        compatible = "ovti,ov2640";
        reg = <0x30>;
        pinctrl-names = "default";
        pinctrl-0 = <&csi1_mclk>;
        clocks = <&ccu CLK_CSI1_MCLK>;
        clock-names = "xvclk";
        assigned-clocks = <&ccu CLK_CSI1_MCLK>;
        assigned-clock-rates = <25000000>; /* 时钟频率 25MHz */
        port {
            ov2640_0: endpoint {
                remote-endpoint = <&csi1_ep>;
                bus-width = <10>;
            };
        };
    };
};
```

### U-Boot 启动参数配置

配置 CMA 内存区域用于摄像头：

```bash
# NFS 网络启动方式（调试用）
setenv bootargs 'console=tty0 console=ttyS0,115200 root=/dev/nfs nfsroot=192.168.80.110:/opt/myrootfs,proto=tcp rw ip=192.168.80.252:192.168.80.110::255.255.255.0::eth0:off cma=8M'

# SD 卡启动方式（生产用）
setenv bootargs 'console=ttyS0,115200 root=/dev/mmcblk0p2 rootwait panic=10 cma=8M'

saveenv
reset
```

**CMA 参数说明**：

- `cma=8M`：分配 8MB 连续内存区域（Contiguous Memory Allocator）
- 用于需要连续物理内存的设备（摄像头、视频编码器等）
- 64MB 内存系统建议设为 8M，平衡摄像头需求和系统可用内存

### OpenCV 摄像头优化

在 Python 中使用 MJPEG 格式提高帧率：

```python
import cv2

cap = cv2.VideoCapture(0)

# 使用 MJPEG 压缩格式，帧率更高
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))

# 设置分辨率（根据实际需求调整）
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
```

**格式选择建议**：

- MJPEG：压缩格式，CPU 占用低，帧率高，适合低性能平台
- YUYV：原始格式，数据量大，帧率低，但画质无损

## 相机系统 (Camera\_page.py)

#### 5.6.1 功能职责

- 使用 OpenCV + V4L2 采集摄像头画面
- 实时预览 (200×150 缩放)
- 拍照保存 JPEG 图片
- 录像保存 AVI 视频

#### . V4L2 摄像头初始化

```python
def start_camera(self):
    # 使用 V4L2 后端打开摄像头
    self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
    
    # 尝试使用 MJPEG 格式 (压缩格式，帧率更高)
    self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))
    
    # CSI 驱动只支持 800×600
    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 800)
    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)
    
    # 单缓冲区，减少延迟
    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    # 启动采集线程
    self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
    self.capture_thread.start()
```

#### 多线程采集架构

```python
┌─────────────────────────────────────────────────────────────┐
│                      主线程 (PyQt5)                          │
│  • UI 更新                                                   │
│  • 按键处理                                                  │
│  • 信号槽通信                                                │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │ _update_frame.emit(rgb)
                              │ (线程安全信号)
┌─────────────────────────────────────────────────────────────┐
│                      采集线程                                │
│  • 读取摄像头帧                                              │
│  • 图像翻转处理                                              │
│  • 预览缩放                                                  │
│  • 录像写入                                                  │
└─────────────────────────────────────────────────────────────┘
```

#### 采集线程实现\*

```python
def _capture_loop(self):
    """采集线程主循环"""
    last_preview_time = 0
    preview_interval = 0.1  # 100ms 预览间隔 (10fps)
    
    while not self.stop_capture and self.cap and self.camera_ok:
        ret, frame = self.cap.read()
        if not ret or frame is None:
            time.sleep(0.02)
            continue
        
        current_time = time.time()
        
        # 图像翻转 (根据摄像头安装方向)
        frame = cv2.flip(frame, -1)
        
        # 保存当前帧用于拍照
        self.current_frame = frame.copy()
        
        # 录像写入 (使用锁保护)
        with self.writer_lock:
            if self.is_recording and self.video_writer is not None:
                small_rec = cv2.resize(frame, (320, 240))
                self.video_writer.write(small_rec)
                self.frame_count += 1
        
        # 预览更新 (限制帧率)
        if current_time - last_preview_time >= preview_interval:
            small = cv2.resize(frame, (self.preview_w, self.preview_h))
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            self._update_frame.emit(rgb.copy())  # 信号发送到主线程
            last_preview_time = current_time
```

#### 主线程预览更新

```python
def _on_frame_update(self, rgb):
    """更新预览 (主线程槽函数)"""
    h, w = rgb.shape[:2]
    qimg = QImage(rgb.data, w, h, w * 3, QImage.Format_RGB888)
    self.ui.label.setPixmap(QPixmap.fromImage(qimg))
```

#### 拍照功能

```python
def take_photo(self):
    if self.is_recording:
        self._notify.emit("录像中")
        return
    
    if not self.camera_ok or self.current_frame is None:
        self._notify.emit("相机未就绪")
        return
    
    frame = self.current_frame.copy()
    path = os.path.join(self.photo_path, f"photo_{time.strftime('%Y%m%d_%H%M%S')}.jpg")
    
    self._notify.emit("保存中...")
    
    def save():
        # 保存 JPEG，质量 85%
        ok = cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        
        # 强制同步文件系统 (嵌入式设备重要)
        try:
            os.sync()
        except:
            pass
        
        if ok and os.path.exists(path) and os.path.getsize(path) > 0:
            self._notify.emit("已保存")
            self.photo_taken.emit(path)
        else:
            self._notify.emit("保存失败")
    
    # 异步保存，不阻塞 UI
    threading.Thread(target=save, daemon=True).start()
```

#### 录像功能

```python
def _start_recording(self):
    """开始录像"""
    self.recording_file = os.path.join(
        self.video_path, 
        f"video_{time.strftime('%Y%m%d_%H%M%S')}.avi"
    )
    
    with self.writer_lock:
        # XVID 编码，6fps，320×240 分辨率
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        self.video_writer = cv2.VideoWriter(
            self.recording_file, 
            fourcc, 
            self.target_fps,  # 6fps
            (320, 240)
        )
        
        self.is_recording = True
        self.frame_count = 0
        self.record_start_time = time.time()

def _stop_recording_now(self):
    """停止录像"""
    self.is_recording = False
    
    # 使用锁安全获取并清空 writer
    with self.writer_lock:
        writer = self.video_writer
        self.video_writer = None
    
    if writer is None:
        return
    
    self.saving = True
    self._notify.emit("保存中...")
    
    def finish():
        duration = time.time() - self.record_start_time
        actual_fps = self.frame_count / duration if duration > 0 else 0
        
        writer.release()
        time.sleep(0.3)  # 等待文件系统同步
        
        if os.path.exists(self.recording_file) and os.path.getsize(self.recording_file) > 1000:
            self._notify.emit("已保存")
        else:
            self._notify.emit("保存失败")
        
        self.saving = False
    
    threading.Thread(target=finish, daemon=True).start()
```

***

## 7. 完整技术复盘

### 系统层关键配置总结

| 模块   | 配置项                | 说明                              |
| ---- | ------------------ | ------------------------------- |
| 内存管理 | Swap 虚拟内存          | **必选**，256MB Swap 文件            |
| 内核参数 | `cma=8M`           | 可选优化，释放 8MB 给系统                 |
| 音频架构 | `/etc/asound.conf` | **必选**，屏蔽数字音频参数                 |
| 环境变量 | `/etc/profile`     | 修正 HOME 路径，设置 QT\_QPA\_PLATFORM |

### CMA 内存优化（可选）

默认 CMA 预留 16MB 给摄像头，如果不需要复杂视频编码，可以改为 8M：

```bash
# 进入 u-boot 命令行（启动时按空格）
setenv bootargs console=ttyS0,115200 root=/dev/mmcblk0p2 rootwait panic=10 cma=8M
saveenv
reset
```

### 常见问题速查表

| 现象                 | 原因          | 解决方案                     | <br />        |
| ------------------ | ----------- | ------------------------ | :------------ |
| OOM Killed         | 物理内存耗尽      | 创建 256MB Swap            | <br />        |
| ALSA Unknown Param | Qt 发送数字音频参数 | 重写 asound.conf           | <br />        |
| mount busy         | 设备已挂载       | 使用 \`mount               | grep mnt\` 检查 |
| 视频画面溢出             | 分辨率/方向不匹配   | MPlayer 加 `-vf rotate=1` | <br />        |
| 声音打架               | 多播放器同时运行    | 播放前 killall 旧进程          | <br />        |

### 调试技巧

1. **按键调试**：打印 `ev_code` 原始值校准键值常量
2. **音频调试**：先用 `aplay` 测试底层，再用 `mplayer` 测试应用层
3. **进程管理**：使用 `subprocess` 前先执行 `killall`，防止僵尸进程占用声卡

# **注意：以上内容仅供参考！！！**
