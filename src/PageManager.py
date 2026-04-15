# PageManager.py - 立体旋转切换页面管理器
import sys
import os
import time

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGraphicsOpacityEffect
from PyQt5.QtCore import (QPropertyAnimation, QEasingCurve, pyqtSignal, 
                          QParallelAnimationGroup, QPoint, QTimer, Qt, QRect, pyqtProperty)
from PyQt5.QtGui import QPainter, QColor, QFont, QLinearGradient, QPainterPath, QPen

try:
    from key_scan import KeyMonitor
except ImportError:
    print("警告: 未找到key_scan模块，将使用虚拟按键监控")
    class KeyMonitor:
        def start(self, callback):
            print("虚拟按键监控已启动")

try:
    from page.Music_page import MusicPage
    from page.MusicPlayer_page import MusicPlayerPage
    from page.Video_page import VideoPage
    from page.Camera_page import CameraPage
    from page.Picture_page import PicturePage
    from page.Delete_page import DeletePage
except ImportError as e:
    print(f"导入页面模块失败: {e}")
    raise


class PrimaryPageCard(QWidget):
    """一级页面卡片 - 圆润现代风格"""
    clicked = pyqtSignal()
    
    def __init__(self, title, icon_type, color, description, parent=None):
        super().__init__(parent)
        self.title = title
        self.icon_type = icon_type
        self.color = color
        self.description = description
        self._scale = 1.0
        self._opacity = 1.0
        
        self.setFixedSize(170, 220)
        self.setAttribute(Qt.WA_OpaquePaintEvent, False)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        
    def get_scale(self):
        return self._scale
    
    def set_scale(self, value):
        self._scale = value
        self.update()
        
    def get_opacity(self):
        return self._opacity
    
    def set_opacity(self, value):
        self._opacity = value
        self.update()
    
    scale = pyqtProperty(float, get_scale, set_scale)
    card_opacity = pyqtProperty(float, get_opacity, set_opacity)
    
    def _draw_icon(self, painter, cx, cy, size):
        """绘制图标"""
        painter.setPen(QPen(QColor(255, 255, 255), 2.5))
        painter.setBrush(QColor(255, 255, 255))
        
        if self.icon_type == 'music':
            # 音符 - 更圆润
            head_w, head_h = size * 0.32, size * 0.22
            painter.drawEllipse(int(cx - head_w/2 - size*0.05), int(cy + size*0.12), int(head_w), int(head_h))
            painter.setPen(QPen(QColor(255, 255, 255), 3))
            painter.drawLine(int(cx + head_w/2 - size*0.05 - 1), int(cy + size*0.22), 
                            int(cx + head_w/2 - size*0.05 - 1), int(cy - size*0.22))
            # 旗帜
            path = QPainterPath()
            path.moveTo(cx + head_w/2 - size*0.05 - 1, cy - size*0.22)
            path.quadTo(cx + size*0.25, cy - size*0.1, cx + head_w/2 - size*0.05 - 1, cy + size*0.02)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(255, 255, 255), 2.5))
            painter.drawPath(path)
        elif self.icon_type == 'video':
            # 播放按钮 - 更圆润
            painter.setBrush(Qt.NoBrush)
            r = size * 0.38
            painter.drawEllipse(int(cx - r), int(cy - r), int(r*2), int(r*2))
            painter.setBrush(QColor(255, 255, 255))
            painter.setPen(Qt.NoPen)
            path = QPainterPath()
            path.moveTo(cx - size*0.1, cy - size*0.15)
            path.lineTo(cx - size*0.1, cy + size*0.15)
            path.lineTo(cx + size*0.18, cy)
            path.closeSubpath()
            painter.drawPath(path)
        elif self.icon_type == 'camera':
            # 相机 - 更圆润
            painter.setBrush(Qt.NoBrush)
            bw, bh = size * 0.6, size * 0.4
            painter.drawRoundedRect(int(cx - bw/2), int(cy - bh/2 + size*0.05), int(bw), int(bh), 8, 8)
            # 镜头
            painter.drawEllipse(int(cx - size*0.14), int(cy - size*0.09), int(size*0.28), int(size*0.28))
            # 取景器
            painter.drawRoundedRect(int(cx - size*0.1), int(cy - bh/2 - size*0.02), int(size*0.2), int(size*0.1), 3, 3)
        elif self.icon_type == 'picture':
            # 图片 - 更圆润
            painter.setBrush(Qt.NoBrush)
            fw, fh = size * 0.55, size * 0.42
            painter.drawRoundedRect(int(cx - fw/2), int(cy - fh/2), int(fw), int(fh), 6, 6)
            # 山峰
            painter.setBrush(QColor(255, 255, 255))
            painter.setPen(Qt.NoPen)
            path = QPainterPath()
            path.moveTo(cx - fw*0.38, cy + fh*0.32)
            path.lineTo(cx - fw*0.12, cy - fh*0.08)
            path.lineTo(cx + fw*0.08, cy + fh*0.12)
            path.lineTo(cx + fw*0.38, cy + fh*0.32)
            path.closeSubpath()
            painter.drawPath(path)
            # 太阳
            painter.drawEllipse(int(cx + fw*0.18), int(cy - fh*0.28), int(size*0.12), int(size*0.12))
        elif self.icon_type == 'delete':
            # 垃圾桶图标
            painter.setBrush(Qt.NoBrush)
            # 桶身
            bw, bh = size * 0.45, size * 0.5
            painter.drawRoundedRect(int(cx - bw/2), int(cy - bh/2 + size*0.1), int(bw), int(bh), 4, 4)
            # 桶盖
            painter.drawLine(int(cx - bw/2 - size*0.08), int(cy - bh/2 + size*0.08), 
                            int(cx + bw/2 + size*0.08), int(cy - bh/2 + size*0.08))
            # 把手
            painter.drawRoundedRect(int(cx - size*0.12), int(cy - bh/2 - size*0.08), int(size*0.24), int(size*0.12), 3, 3)
            # 桶身竖线
            painter.drawLine(int(cx - size*0.1), int(cy), int(cx - size*0.1), int(cy + size*0.25))
            painter.drawLine(int(cx + size*0.1), int(cy), int(cx + size*0.1), int(cy + size*0.25))
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self._opacity < 0.01:
            return
        
        painter.setOpacity(self._opacity)
        
        w = int(self.width() * self._scale)
        h = int(self.height() * self._scale)
        x = (self.width() - w) // 2
        y = (self.height() - h) // 2
        
        radius = 20  # 更大圆角
        
        painter.setPen(Qt.NoPen)
        
        # 多层阴影增强立体感
        painter.setBrush(QColor(0, 0, 0, 50))
        painter.drawRoundedRect(x + 6, y + 6, w, h, radius, radius)
        painter.setBrush(QColor(0, 0, 0, 90))
        painter.drawRoundedRect(x + 3, y + 3, w, h, radius, radius)
        
        # 底色 - 稍暗
        base_color = QColor(self.color)
        dark_color = base_color.darker(130)
        painter.setBrush(dark_color)
        painter.drawRoundedRect(x, y, w, h, radius, radius)
        
        # 主面板 - 内缩形成边框效果
        painter.setBrush(base_color)
        painter.drawRoundedRect(x + 2, y + 2, w - 4, h - 5, radius - 2, radius - 2)
        
        # 顶部高亮区域 - 圆润
        painter.setBrush(QColor(255, 255, 255, 90))
        painter.drawRoundedRect(x + 6, y + 6, w - 12, 12, 6, 6)
        
        # 内边框高亮 - 圆润
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.5))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(x + 3, y + 3, w - 6, h - 8, radius - 3, radius - 3)
        
        # 图标区域
        icon_cx = x + w // 2
        icon_cy = y + int(55 * self._scale)
        icon_size = int(46 * self._scale)
        
        # 图标圆形背景 - 柔和
        painter.setPen(Qt.NoPen)
        glow_r = int(icon_size * 0.58)
        painter.setBrush(QColor(0, 0, 0, 40))
        painter.drawEllipse(int(icon_cx - glow_r + 1), int(icon_cy - glow_r + 1), 
                           int(glow_r * 2), int(glow_r * 2))
        painter.setBrush(QColor(255, 255, 255, 40))
        painter.drawEllipse(int(icon_cx - glow_r), int(icon_cy - glow_r), 
                           int(glow_r * 2), int(glow_r * 2))
        
        # 绘制图标
        self._draw_icon(painter, icon_cx, icon_cy, icon_size)
        
        # 标题
        painter.setPen(QColor(255, 255, 255))
        font = QFont()
        font.setPixelSize(int(16 * self._scale))
        font.setBold(True)
        painter.setFont(font)
        title_rect = QRect(x, y + int(98 * self._scale), w, int(20 * self._scale))
        painter.drawText(title_rect, Qt.AlignCenter, self.title)
        
        # 描述区域 - 圆润凹陷
        desc_bg_y = y + int(120 * self._scale)
        desc_bg_h = int(30 * self._scale)
        painter.setBrush(QColor(0, 0, 0, 45))
        painter.drawRoundedRect(x + 10, desc_bg_y, w - 20, desc_bg_h, 10, 10)
        
        font.setPixelSize(int(9 * self._scale))
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor(255, 255, 255, 230))
        desc_rect = QRect(x + 10, desc_bg_y + 2, w - 20, desc_bg_h - 2)
        painter.drawText(desc_rect, Qt.AlignCenter | Qt.TextWordWrap, self.description)
        
        # ENTER 按钮 - 胶囊形
        if self._scale > 0.9:
            btn_y = y + int(160 * self._scale)
            btn_h = int(20 * self._scale)
            btn_w = int(64 * self._scale)
            btn_x = x + (w - btn_w) // 2
            
            # 按钮阴影
            painter.setBrush(QColor(0, 0, 0, 70))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(btn_x + 2, btn_y + 2, btn_w, btn_h, btn_h // 2, btn_h // 2)
            
            # 按钮主体
            painter.setBrush(QColor(255, 255, 255, 55))
            painter.drawRoundedRect(btn_x, btn_y, btn_w, btn_h, btn_h // 2, btn_h // 2)
            
            # 按钮高亮边
            painter.setPen(QPen(QColor(255, 255, 255, 100), 1))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(btn_x, btn_y, btn_w, btn_h, btn_h // 2, btn_h // 2)
            
            font.setPixelSize(int(9 * self._scale))
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QColor(255, 255, 255, 220))
            painter.drawText(QRect(btn_x, btn_y, btn_w, btn_h), Qt.AlignCenter, "ENTER")


class Carousel3D(QWidget):
    """3D立体旋转轮播 - 圆润现代风格"""
    page_changed = pyqtSignal(int)
    enter_page = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(240, 320)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.setAutoFillBackground(False)
        
        self.cards = []
        self.current_index = 0
        self.is_animating = False
        self.animation_duration = 280
        self._animations = []
        
        self.functions = [
            {"title": "音乐", "icon_type": "music", "color": "#4facfe", "desc": "播放本地音乐\n支持多种格式"},
            {"title": "视频", "icon_type": "video", "color": "#ff6b6b", "desc": "播放本地视频\n流畅播放体验"},
            {"title": "相机", "icon_type": "camera", "color": "#43e97b", "desc": "拍照和录像\n记录精彩瞬间"},
            {"title": "图片", "icon_type": "picture", "color": "#fa709a", "desc": "浏览本地图片\n支持多种格式"},
            {"title": "删除", "icon_type": "delete", "color": "#e94560", "desc": "删除本地文件\n音乐视频图片"},
        ]
        
        self._create_cards()
        self._update_card_positions()
        
    def _create_cards(self):
        for func in self.functions:
            card = PrimaryPageCard(
                func["title"], 
                func["icon_type"], 
                func["color"], 
                func["desc"],
                self
            )
            self.cards.append(card)
            card.show()
    
    def _update_card_positions(self, animated=False):
        n = len(self.cards)
        # 卡片尺寸 170x220
        center_x = (self.width() - 170) // 2
        center_y = 38  # 高亮卡片稍微上移，更突出
        
        # 先设置层级：后面的卡片先绘制，当前卡片最后绘制（最上层）
        for i, card in enumerate(self.cards):
            diff = i - self.current_index
            if diff > n // 2:
                diff -= n
            elif diff < -n // 2:
                diff += n
            if abs(diff) == 2:
                card.lower()
            elif abs(diff) == 1:
                pass  # 中间层
            elif diff == 0:
                card.raise_()
        
        for i, card in enumerate(self.cards):
            diff = i - self.current_index
            if diff > n // 2:
                diff -= n
            elif diff < -n // 2:
                diff += n
            
            if diff == 0:
                # 当前高亮卡片 - 居中、最大、完全不透明
                target_x, target_y = center_x, center_y
                target_scale, target_opacity = 1.0, 1.0
            elif diff == 1:
                # 左侧堆叠卡片 - 偏左，等高，缩小，半透明
                target_x, target_y = center_x - 45, center_y
                target_scale, target_opacity = 0.78, 0.55
            elif diff == -1:
                # 右侧堆叠卡片 - 偏右，等高，缩小，半透明
                target_x, target_y = center_x + 45, center_y
                target_scale, target_opacity = 0.78, 0.55
            else:
                # 更远的卡片 - 隐藏在后面
                target_x, target_y = center_x, center_y
                target_scale, target_opacity = 0.6, 0.0
            
            if animated:
                self._animate_card(card, target_x, target_y, target_scale, target_opacity)
            else:
                card.move(target_x, target_y)
                card.set_scale(target_scale)
                card.set_opacity(target_opacity)
    
    def _animate_card(self, card, target_x, target_y, target_scale, target_opacity):
        pos_anim = QPropertyAnimation(card, b"pos")
        pos_anim.setDuration(self.animation_duration)
        pos_anim.setStartValue(card.pos())
        pos_anim.setEndValue(QPoint(target_x, target_y))
        pos_anim.setEasingCurve(QEasingCurve.OutCubic)
        
        scale_anim = QPropertyAnimation(card, b"scale")
        scale_anim.setDuration(self.animation_duration)
        scale_anim.setStartValue(card.scale)
        scale_anim.setEndValue(target_scale)
        scale_anim.setEasingCurve(QEasingCurve.OutCubic)
        
        opacity_anim = QPropertyAnimation(card, b"card_opacity")
        opacity_anim.setDuration(self.animation_duration)
        opacity_anim.setStartValue(card.card_opacity)
        opacity_anim.setEndValue(target_opacity)
        opacity_anim.setEasingCurve(QEasingCurve.OutCubic)
        
        pos_anim.start()
        scale_anim.start()
        opacity_anim.start()
        
        self._animations.extend([pos_anim, scale_anim, opacity_anim])
    
    def next_card(self):
        if self.is_animating:
            return
        self.is_animating = True
        self.current_index = (self.current_index + 1) % len(self.cards)
        self._update_card_positions(animated=True)
        self.update()  # 刷新指示器
        QTimer.singleShot(self.animation_duration, self._on_animation_finished)
    
    def prev_card(self):
        if self.is_animating:
            return
        self.is_animating = True
        self.current_index = (self.current_index - 1) % len(self.cards)
        self._update_card_positions(animated=True)
        self.update()  # 刷新指示器
        QTimer.singleShot(self.animation_duration, self._on_animation_finished)
    
    def _on_animation_finished(self):
        self.is_animating = False
        self._animations.clear()
        self.page_changed.emit(self.current_index)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 纯色深色背景
        painter.fillRect(self.rect(), QColor("#1a1a2e"))
        
        painter.setPen(Qt.NoPen)
        
        # 简单箭头指示
        painter.setBrush(QColor(255, 255, 255, 50))
        
        # 左箭头
        left_arrow = QPainterPath()
        left_arrow.moveTo(18, 160)
        left_arrow.lineTo(8, 150)
        left_arrow.lineTo(8, 170)
        left_arrow.closeSubpath()
        painter.drawPath(left_arrow)
        
        # 右箭头
        right_arrow = QPainterPath()
        right_arrow.moveTo(222, 160)
        right_arrow.lineTo(232, 150)
        right_arrow.lineTo(232, 170)
        right_arrow.closeSubpath()
        painter.drawPath(right_arrow)
        
        # 页面指示器 - 简单圆点
        dot_y = 300
        dot_spacing = 16
        total_width = len(self.cards) * dot_spacing
        start_x = (self.width() - total_width) // 2
        
        for i in range(len(self.cards)):
            x = start_x + i * dot_spacing
            if i == self.current_index:
                painter.setBrush(QColor(self.functions[i]["color"]))
                painter.drawRoundedRect(x, dot_y, 10, 5, 2, 2)
            else:
                painter.setBrush(QColor(255, 255, 255, 80))
                painter.drawEllipse(x + 3, dot_y, 4, 4)


class SecondaryPageContainer(QWidget):
    """二级页面容器 - 带动画效果"""
    back_to_primary = pyqtSignal()
    back_to_home = pyqtSignal()
    animation_finished = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(240, 320)
        self.current_page = None
        self.pages = {}
        self._is_animating = False
        self._anim_group = None
        
    def set_page(self, page_widget, page_name):
        """设置当前显示的页面"""
        # 隐藏当前页面
        if self.current_page:
            self.current_page.hide()
        
        # 显示新页面
        page_widget.setParent(self)
        page_widget.setGeometry(0, 0, 240, 320)
        page_widget.show()
        page_widget.raise_()
        self.current_page = page_widget
        self.pages[page_name] = page_widget
    
    def show_with_animation(self, direction='in'):
        """带动画显示容器
        direction: 'in' 进入动画, 'out' 退出动画
        """
        self._is_animating = True
        
        if direction == 'in':
            # 进入动画：从右侧滑入
            self.move(60, 0)  # 起始位置稍微偏右
            self.show()
            self.raise_()  # 确保在最上层
            
            # 位置动画
            pos_anim = QPropertyAnimation(self, b"pos")
            pos_anim.setDuration(220)
            pos_anim.setStartValue(QPoint(60, 0))
            pos_anim.setEndValue(QPoint(0, 0))
            pos_anim.setEasingCurve(QEasingCurve.OutCubic)
            pos_anim.finished.connect(self._on_animation_finished)
            pos_anim.start()
            self._anim_group = pos_anim
        else:
            # 退出动画：向右滑出
            pos_anim = QPropertyAnimation(self, b"pos")
            pos_anim.setDuration(180)
            pos_anim.setStartValue(QPoint(0, 0))
            pos_anim.setEndValue(QPoint(60, 0))
            pos_anim.setEasingCurve(QEasingCurve.InCubic)
            pos_anim.finished.connect(self._on_exit_animation_finished)
            pos_anim.start()
            self._anim_group = pos_anim
    
    def _on_animation_finished(self):
        """进入动画完成"""
        self._is_animating = False
        self.move(0, 0)  # 确保位置正确
        self.animation_finished.emit()
    
    def _on_exit_animation_finished(self):
        """退出动画完成"""
        self._is_animating = False
        self.hide()
        self.move(0, 0)  # 重置位置
        self.animation_finished.emit()
    
    def hide_current(self):
        """隐藏当前页面"""
        if self.current_page:
            self.current_page.hide()
            self.current_page = None
    
    def is_animating(self):
        return self._is_animating


class PageManager:
    """页面管理器 - 一级/二级页面切换（带动画）"""
    def __init__(self, parent=None):
        self.parent = parent
        self.key_monitor = KeyMonitor()
        
        # 当前层级: 'primary' 或 'secondary'
        self.current_level = 'primary'
        
        # 页面历史栈 - 用于返回上级页面
        self.page_history = []
        
        # 双击检测
        self.last_home_press = 0
        self.double_click_threshold = 0.5  # 500ms内双击
        
        # 动画状态
        self._is_transitioning = False
        
        # 创建一级页面（3D轮播）
        self.primary_carousel = Carousel3D(parent)
        self.primary_carousel.setGeometry(0, 0, 240, 320)
        self.primary_carousel.page_changed.connect(self._on_primary_page_changed)
        
        # 为一级页面添加透明度效果
        self.primary_opacity_effect = QGraphicsOpacityEffect(self.primary_carousel)
        self.primary_carousel.setGraphicsEffect(self.primary_opacity_effect)
        self.primary_opacity_effect.setOpacity(1.0)
        
        # 创建二级页面容器
        self.secondary_container = SecondaryPageContainer(parent)
        self.secondary_container.setGeometry(0, 0, 240, 320)
        self.secondary_container.hide()
        self.secondary_container.back_to_primary.connect(self._back_to_primary)
        self.secondary_container.back_to_home.connect(self._back_to_home)
        self.secondary_container.animation_finished.connect(self._on_transition_finished)
        
        # 二级页面实例
        self.music_page = None
        self.music_player_page = None  # 音乐播放器页面
        self.video_page = None
        self.camera_page = None
        self.picture_page = None
        self.delete_page = None
        
        # 页面名称映射
        self.page_names = ['music', 'video', 'camera', 'picture', 'delete']
        
        # 当前二级页面名称
        self.current_secondary_page = None
    
    def _on_primary_page_changed(self, index):
        """一级页面切换回调"""
        print(f"一级页面切换到: {self.page_names[index]}")
    
    def _on_transition_finished(self):
        """页面切换动画完成"""
        self._is_transitioning = False
    
    def _animate_primary_out(self, callback=None):
        """一级页面退出动画"""
        anim = QPropertyAnimation(self.primary_opacity_effect, b"opacity")
        anim.setDuration(150)
        anim.setStartValue(1.0)
        anim.setEndValue(0.0)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        
        def on_finished():
            self.primary_carousel.hide()
            self.primary_opacity_effect.setOpacity(1.0)  # 重置
            if callback:
                callback()
        
        anim.finished.connect(on_finished)
        anim.start()
        self._primary_anim = anim  # 保持引用
    
    def _animate_primary_in(self, callback=None):
        """一级页面进入动画"""
        self.primary_opacity_effect.setOpacity(0.0)
        self.primary_carousel.show()
        
        anim = QPropertyAnimation(self.primary_opacity_effect, b"opacity")
        anim.setDuration(200)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        if callback:
            anim.finished.connect(callback)
        anim.start()
        self._primary_anim = anim
    
    def _enter_secondary_page(self, index):
        """进入二级页面（带动画）"""
        if self._is_transitioning:
            return
        
        self._is_transitioning = True
        self.current_level = 'secondary'
        page_name = self.page_names[index]
        
        # 清空历史栈（从一级页面进入）
        self.page_history = []
        self.current_secondary_page = page_name
        
        # 创建或获取二级页面
        page = self._get_or_create_page(page_name)
        
        # 设置二级页面
        self.secondary_container.set_page(page, page_name)
        
        # 一级页面淡出
        self._animate_primary_out()
        
        # 二级页面滑入
        self.secondary_container.show_with_animation('in')
        
        # 切换按键监控到二级页面
        self.key_monitor.start(self._handle_secondary_key)
        
        print(f"进入二级页面: {page_name}")
    
    def _get_or_create_page(self, page_name):
        """获取或创建页面实例"""
        if page_name == 'music':
            if not self.music_page:
                self.music_page = MusicPage()
                self.music_page.main_page.connect(self._back_to_primary)
                self.music_page.enter_player_page.connect(self._enter_music_player)
            return self.music_page
        elif page_name == 'music_player':
            if not self.music_player_page:
                self.music_player_page = MusicPlayerPage()
                self.music_player_page.back_to_list.connect(self._back_to_music_list)
                self.music_player_page.song_changed.connect(self._sync_music_index)
            return self.music_player_page
        elif page_name == 'video':
            if not self.video_page:
                self.video_page = VideoPage()
                self.video_page.main_page.connect(self._back_to_primary)
                self.video_page.video_stop_signal.connect(self._handle_video_stop)
                self.video_page.back_to_previous.connect(self._back_to_previous_page)
            return self.video_page
        elif page_name == 'camera':
            if not self.camera_page:
                self.camera_page = CameraPage()
                self.camera_page.main_page.connect(self._back_to_primary)
                self.camera_page.show_picture_page.connect(lambda: self._switch_secondary_page('picture'))
            return self.camera_page
        elif page_name == 'picture':
            if not self.picture_page:
                self.picture_page = PicturePage()
                self.picture_page.main_page.connect(self._back_to_primary)
                self.picture_page.picture_close_signal.connect(self._handle_picture_close)
                self.picture_page.back_to_previous.connect(self._back_to_previous_page)
            return self.picture_page
        elif page_name == 'delete':
            if not self.delete_page:
                self.delete_page = DeletePage()
                self.delete_page.main_page.connect(self._back_to_primary)
            return self.delete_page
        return None
    
    def _switch_secondary_page(self, page_name):
        """在二级页面之间切换（保存历史）"""
        if self._is_transitioning:
            return
        
        # 保存当前页面到历史栈
        if self.current_secondary_page:
            self.page_history.append(self.current_secondary_page)
        
        self.current_secondary_page = page_name
        page = self._get_or_create_page(page_name)
        self.secondary_container.set_page(page, page_name)
        print(f"切换到: {page_name}, 历史栈: {self.page_history}")
    
    def _back_to_primary(self):
        """返回一级页面（带动画）"""
        if self._is_transitioning:
            return
        
        self._is_transitioning = True
        self._stop_all_media()
        self.current_level = 'primary'
        
        # 清空历史栈
        self.page_history = []
        self.current_secondary_page = None
        
        # 二级页面滑出
        self.secondary_container.show_with_animation('out')
        
        # 一级页面淡入
        self._animate_primary_in(lambda: self._on_transition_finished())
        
        # 切换按键监控到一级页面
        self.key_monitor.start(self._handle_primary_key)
        
        print("返回一级页面")
    
    def _back_to_previous_page(self):
        """返回上一个页面（历史栈）"""
        if self._is_transitioning:
            return
        
        if self.page_history:
            # 从历史栈弹出上一个页面
            prev_page = self.page_history.pop()
            self.current_secondary_page = prev_page
            page = self._get_or_create_page(prev_page)
            self.secondary_container.set_page(page, prev_page)
            print(f"返回历史页面: {prev_page}, 剩余历史: {self.page_history}")
        else:
            # 历史栈为空，返回一级页面
            self._back_to_primary()
    
    def _back_to_home(self):
        """返回主页（第一个功能，带动画）"""
        if self._is_transitioning:
            return
        
        self._is_transitioning = True
        self._stop_all_media()
        self.current_level = 'primary'
        
        # 清空历史栈
        self.page_history = []
        self.current_secondary_page = None
        
        # 重置到第一个功能
        self.primary_carousel.current_index = 0
        self.primary_carousel._update_card_positions()
        
        # 二级页面滑出
        self.secondary_container.show_with_animation('out')
        
        # 一级页面淡入
        self._animate_primary_in(lambda: self._on_transition_finished())
        
        # 切换按键监控到一级页面
        self.key_monitor.start(self._handle_primary_key)
        
        print("返回主页")
    
    def _enter_music_player(self):
        """进入音乐播放器页面"""
        if self._is_transitioning:
            return
        
        # 确保音乐列表页面已创建
        if not self.music_page:
            return
        
        # 保存当前页面到历史栈
        if self.current_secondary_page:
            self.page_history.append(self.current_secondary_page)
        
        self.current_secondary_page = 'music_player'
        
        # 创建或获取播放器页面
        player_page = self._get_or_create_page('music_player')
        
        # 传递音乐数据到播放器页面
        player_page.set_music_data(
            self.music_page.music_names,
            self.music_page.music_index,
            self.music_page.file_path
        )
        
        # 设置页面
        self.secondary_container.set_page(player_page, 'music_player')
        print(f"进入音乐播放器, 歌曲索引: {self.music_page.music_index}")
    
    def _back_to_music_list(self):
        """从播放器返回音乐列表"""
        if self._is_transitioning:
            return
        
        # 从历史栈返回
        self._back_to_previous_page()
    
    def _sync_music_index(self, index):
        """同步音乐索引到列表页面"""
        if self.music_page:
            self.music_page.music_index = index
            self.music_page.ui.listWidget.setCurrentRow(index)
            self.music_page._update_now_playing()
    
    def _stop_all_media(self):
        """停止所有媒体"""
        if self.music_page and hasattr(self.music_page, 'music_stop'):
            self.music_page.music_stop()
        if self.music_player_page and hasattr(self.music_player_page, 'stop_play'):
            self.music_player_page.stop_play()
        if self.video_page and hasattr(self.video_page, 'video_stop'):
            self.video_page.video_stop()
        if self.picture_page and hasattr(self.picture_page, 'picture_close'):
            self.picture_page.picture_close()
        if self.camera_page and hasattr(self.camera_page, 'cleanup'):
            self.camera_page.cleanup()
    
    def _handle_primary_key(self, key):
        """处理一级页面按键"""
        if self.primary_carousel.is_animating or self._is_transitioning:
            return
        
        if key == "next":
            # next键 - 向右切换到下一个功能
            self.primary_carousel.next_card()
        elif key == "prev":
            # prev键 - 向左切换到上一个功能
            self.primary_carousel.prev_card()
        elif key == "enter":
            self._enter_secondary_page(self.primary_carousel.current_index)
        elif key == "home":
            # 一级页面按home返回第一个功能
            if self.primary_carousel.current_index != 0:
                self.primary_carousel.current_index = 0
                self.primary_carousel._update_card_positions(animated=True)
    
    def _handle_secondary_key(self, key):
        """处理二级页面按键"""
        if self._is_transitioning:
            return
        
        current_time = time.time()
        
        if key == "home":
            # 先让页面处理 home 键
            current_page = self.secondary_container.current_page
            if current_page and hasattr(current_page, 'handle_home_key'):
                # 如果页面有 handle_home_key 方法，让页面决定是否处理
                if current_page.handle_home_key():
                    return  # 页面已处理，不再继续
            
            # 页面未处理，由 PageManager 处理
            # 检测双击
            if current_time - self.last_home_press < self.double_click_threshold:
                # 双击 - 返回主页
                self._back_to_home()
                self.last_home_press = 0
            else:
                # 单击 - 返回一级页面
                self.last_home_press = current_time
                # 延迟执行，等待可能的双击
                QTimer.singleShot(int(self.double_click_threshold * 1000), 
                                  lambda: self._check_single_home_press(current_time))
        else:
            # 其他按键传递给当前二级页面
            current_page = self.secondary_container.current_page
            if current_page and hasattr(current_page, 'handle_key'):
                current_page.handle_key(key)
    
    def _check_single_home_press(self, press_time):
        """检查是否为单击home"""
        if self._is_transitioning:
            return
        if self.last_home_press == press_time:
            # 确认是单击，返回上一个页面（历史栈）
            self._back_to_previous_page()
            self.last_home_press = 0
    
    def _handle_video_stop(self):
        """视频停止处理"""
        if self.video_page:
            self.video_page.video_stop()
    
    def _handle_picture_close(self):
        """图片关闭处理"""
        if self.picture_page:
            self.picture_page.picture_close()
    
    def show_mymain_page(self):
        """显示主页面"""
        self.primary_carousel.show()
        self.key_monitor.start(self._handle_primary_key)
