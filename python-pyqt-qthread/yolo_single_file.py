"""
YOLO 目标检测应用程序 - 展示两种 QThread 使用模式

这个程序演示了两种不同的 PyQt QThread 使用模式：
1. 模式1: 直接继承 QThread（原始 yolo 项目的方式）
2. 模式2: QObject + moveToThread（2.py 项目的方式）

通过配置可以选择使用哪种模式，便于比较两种实现方式的差异。

功能特性：
- 实时 YOLOv4 目标检测
- 支持视频文件和摄像头输入
- 两种 QThread 使用模式对比
- 详细的代码注释说明差异
- 完整的资源管理和错误处理

作者: Kilo Code
日期: 2025-10-28
"""

import sys
import os
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QLabel, QPushButton, QLineEdit, QFileDialog, QTextEdit, 
                            QFrame, QScrollArea, QComboBox, QGroupBox, QRadioButton,
                            QButtonGroup, QCheckBox)
from PyQt5.QtGui import QFont, QPixmap, QImage
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QObject

# ============================================================================
# 抽象基类 - 定义统一的接口
# ============================================================================

class YoloWorkerBase:
    """
    YOLO 工作器抽象基类
    
    这个基类定义了两种实现模式都需要实现的接口，
    确保两种模式在使用上的一致性。
    """
    
    # 定义通用信号 - 两种模式都需要这些信号
    processed_frame_signal = None  # 发送处理后的图像
    status_update_signal = None    # 发送状态更新
    error_signal = None           # 发送错误信息
    finished = None              # 发送完成信号
    
    def __init__(self, model_cfg, model_weights, classes_file):
        """
        初始化 YOLO 工作器
        
        Args:
            model_cfg: 模型配置文件路径
            model_weights: 模型权重文件路径
            classes_file: 类别名称文件路径
        """
        self.model_cfg = model_cfg
        self.model_weights = model_weights
        self.classes_file = classes_file
        self.net = None
        self.classes = []
        self.output_layers = []
        self.video_source = None
        self.cap = None
        self._running = False
        
    def load_model(self):
        """
        加载 YOLO 模型
        
        这个方法在两种模式中是相同的，
        因为它不涉及线程相关的操作。
        """
        try:
            self.status_update_signal.emit("正在加载YOLO模型...")
            # 加载网络
            self.net = cv2.dnn.readNetFromDarknet(self.model_cfg, self.model_weights)
            self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
            self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
            
            # 加载类别名称
            with open(self.classes_file, 'r') as f:
                self.classes = [line.strip() for line in f.readlines()]
            
            # 获取输出层名称
            layer_names = self.net.getLayerNames()
            self.output_layers = [layer_names[i[0] - 1] for i in self.net.getUnconnectedOutLayers()]
            
            self.status_update_signal.emit("模型加载完成")
            return True
        except Exception as e:
            self.error_signal.emit(f"模型加载失败: {str(e)}")
            return False
    
    def set_video_source(self, source):
        """设置视频源"""
        self.video_source = source
    
    def process_frame(self, frame):
        """
        处理单帧图像的 YOLO 检测
        
        这个方法在两种模式中是相同的，
        因为它只涉及图像处理逻辑。
        """
        # 创建帧的副本用于显示
        display_frame = frame.copy()
        
        # YOLO检测
        blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        self.net.setInput(blob)
        outs = self.net.forward(self.output_layers)
        
        # 处理检测结果
        class_ids = []
        confidences = []
        boxes = []
        
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                if confidence > 0.5:  # 置信度阈值
                    center_x = int(detection[0] * frame.shape[1])
                    center_y = int(detection[1] * frame.shape[0])
                    w = int(detection[2] * frame.shape[1])
                    h = int(detection[3] * frame.shape[0])
                    
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)
                    
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)
        
        # 非极大值抑制
        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        
        # 绘制检测结果
        font = cv2.FONT_HERSHEY_PLAIN
        for i in range(len(boxes)):
            if i in indexes:
                x, y, w, h = boxes[i]
                label = str(self.classes[class_ids[i]])
                confidence = confidences[i]
                color = (0, 255, 0)
                
                # 绘制边界框
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), color, 2)
                
                # 绘制标签和置信度
                text = f"{label}: {confidence:.2f}"
                cv2.putText(display_frame, text, (x, y + 30), font, 2, color, 2)
        
        return display_frame, len(indexes) if len(indexes) > 0 else 0
    
    def convert_to_qt_format(self, frame):
        """
        将 OpenCV 图像转换为 Qt 格式
        
        这个方法在两种模式中是相同的。
        """
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        return QPixmap.fromImage(qt_image)
    
    def stop(self):
        """停止检测"""
        self._running = False
        if self.cap:
            self.cap.release()

# ============================================================================
# 模式1: 直接继承 QThread（原始 yolo 项目的方式）
# ============================================================================

class YoloWorkerThread(QThread, YoloWorkerBase):
    """
    模式1: 直接继承 QThread 的 YOLO 工作器
    
    特点：
    - 直接继承 QThread 类
    - 重写 run() 方法实现任务逻辑
    - 线程生命周期与对象绑定
    - 实现简单直接，适合简单任务
    
    优点：
    - 代码结构清晰
    - 学习曲线较低
    - 适合快速原型开发
    
    缺点：
    - 线程与对象紧耦合
    - 难以在多个线程间共享对象
    - 不符合 Qt 的对象-线程分离理念
    """
    
    # 定义信号 - 必须在类级别定义
    processed_frame_signal = pyqtSignal(QPixmap)
    status_update_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    finished = pyqtSignal()
    
    def __init__(self, model_cfg, model_weights, classes_file):
        """
        初始化 YOLO 工作器线程
        
        注意：这里需要调用两个父类的 __init__ 方法
        """
        QThread.__init__(self)  # 初始化 QThread
        YoloWorkerBase.__init__(self, model_cfg, model_weights, classes_file)  # 初始化基类
        
    def run(self):
        """
        重写 QThread 的 run 方法
        
        这是模式1的核心：直接在 run() 方法中实现任务逻辑。
        当调用 start() 时，这个方法会在新线程中执行。
        """
        if not self.load_model():
            return
            
        if not self.video_source:
            self.error_signal.emit("未设置视频源")
            return
            
        try:
            # 打开视频文件或摄像头
            self.cap = cv2.VideoCapture(self.video_source)
            if not self.cap.isOpened():
                self.error_signal.emit(f"无法打开视频源: {self.video_source}")
                return
                
            self.status_update_signal.emit("开始检测...")
            self._running = True
            
            while self._running:
                ret, frame = self.cap.read()
                if not ret:
                    break
                    
                # 处理帧
                display_frame, detection_count = self.process_frame(frame)
                
                # 转换为 Qt 格式并发送信号
                pixmap = self.convert_to_qt_format(display_frame)
                self.processed_frame_signal.emit(pixmap)
                
                # 更新状态
                self.status_update_signal.emit(f"检测到 {detection_count} 个对象")
                
                # 控制帧率
                self.msleep(30)  # 约30fps
                
        except Exception as e:
            self.error_signal.emit(f"处理过程中出错: {str(e)}")
        finally:
            if self.cap:
                self.cap.release()
            self.status_update_signal.emit("检测已停止")
            self.finished.emit()

# ============================================================================
# 模式2: QObject + moveToThread（2.py 项目的方式）
# ============================================================================

class YoloWorkerObject(QObject, YoloWorkerBase):
    """
    模式2: QObject + moveToThread 的 YOLO 工作器
    
    特点：
    - 继承 QObject 而不是 QThread
    - 使用 moveToThread() 将对象移动到线程中
    - 通过信号槽机制控制任务执行
    - 对象与线程解耦
    
    优点：
    - 符合 Qt 设计理念
    - 对象与线程解耦
    - 更好的资源管理
    - 可以在线程间移动对象
    - 更灵活的控制机制
    
    缺点：
    - 实现相对复杂
    - 需要更多的样板代码
    - 学习曲线较陡峭
    """
    
    # 定义信号 - 必须在类级别定义
    processed_frame_signal = pyqtSignal(QPixmap)
    status_update_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    finished = pyqtSignal()
    
    def __init__(self, model_cfg, model_weights, classes_file):
        """
        初始化 YOLO 工作器对象
        
        注意：这里需要调用两个父类的 __init__ 方法
        """
        QObject.__init__(self)  # 初始化 QObject
        YoloWorkerBase.__init__(self, model_cfg, model_weights, classes_file)  # 初始化基类
        
    def run_task(self):
        """
        执行 YOLO 检测任务
        
        这是模式2的核心：任务逻辑在独立的方法中实现，
        通过信号槽机制触发执行，而不是直接重写 run() 方法。
        """
        if not self.load_model():
            return
            
        if not self.video_source:
            self.error_signal.emit("未设置视频源")
            return
            
        try:
            # 打开视频文件或摄像头
            self.cap = cv2.VideoCapture(self.video_source)
            if not self.cap.isOpened():
                self.error_signal.emit(f"无法打开视频源: {self.video_source}")
                return
                
            self.status_update_signal.emit("开始检测...")
            self._running = True
            
            while self._running:
                ret, frame = self.cap.read()
                if not ret:
                    break
                    
                # 处理帧
                display_frame, detection_count = self.process_frame(frame)
                
                # 转换为 Qt 格式并发送信号
                pixmap = self.convert_to_qt_format(display_frame)
                self.processed_frame_signal.emit(pixmap)
                
                # 更新状态
                self.status_update_signal.emit(f"检测到 {detection_count} 个对象")
                
                # 控制帧率
                self.msleep(30)  # 约30fps
                
        except Exception as e:
            self.error_signal.emit(f"处理过程中出错: {str(e)}")
        finally:
            if self.cap:
                self.cap.release()
            self.status_update_signal.emit("检测已停止")
            self.finished.emit()

# ============================================================================
# 主窗口类 - 支持两种模式
# ============================================================================

class MainWindow(QMainWindow):
    """
    主窗口类 - 支持两种 QThread 使用模式
    
    这个类展示了如何在同一个应用程序中使用两种不同的线程模式，
    通过配置可以选择使用哪种实现。
    """
    
    def __init__(self):
        super().__init__()
        self.yolo_worker = None
        self.thread = None  # 模式2需要额外的线程对象
        self.use_mode1 = True  # 默认使用模式1
        self.init_ui()
        
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("YOLOv4 目标检测 - QThread 模式对比")
        self.setGeometry(100, 100, 1200, 900)
        
        # 创建中心部件和主布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # 创建模式选择面板
        mode_panel = self.create_mode_panel()
        main_layout.addWidget(mode_panel)
        
        # 创建顶部控制面板
        control_panel = self.create_control_panel()
        main_layout.addWidget(control_panel)
        
        # 创建中间显示区域
        display_area = self.create_display_area()
        main_layout.addWidget(display_area)
        
        # 创建底部状态面板
        status_panel = self.create_status_panel()
        main_layout.addWidget(status_panel)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QFrame {
                background-color: white;
                border-radius: 5px;
                padding: 10px;
                margin: 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
    def create_mode_panel(self):
        """创建模式选择面板"""
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(frame)
        
        # 模式选择组
        mode_group = QGroupBox("QThread 使用模式选择")
        mode_layout = QVBoxLayout(mode_group)
        
        # 模式1单选按钮
        self.mode1_radio = QRadioButton("模式1: 继承 QThread")
        self.mode1_radio.setChecked(True)
        self.mode1_radio.setToolTip("直接继承 QThread，重写 run() 方法\n优点：简单直接，学习曲线低\n缺点：线程与对象紧耦合")
        mode_layout.addWidget(self.mode1_radio)
        
        # 模式2单选按钮
        self.mode2_radio = QRadioButton("模式2: QObject + moveToThread")
        self.mode2_radio.setToolTip("继承 QObject，使用 moveToThread()\n优点：符合Qt设计理念，对象与线程解耦\n缺点：实现相对复杂")
        mode_layout.addWidget(self.mode2_radio)
        
        # 按钮组
        self.mode_button_group = QButtonGroup()
        self.mode_button_group.addButton(self.mode1_radio, 1)
        self.mode_button_group.addButton(self.mode2_radio, 2)
        self.mode_button_group.buttonClicked.connect(self.on_mode_changed)
        
        # 模式说明
        self.mode_info = QTextEdit()
        self.mode_info.setMaximumHeight(80)
        self.mode_info.setReadOnly(True)
        self.update_mode_info()
        
        layout.addWidget(mode_group)
        layout.addWidget(self.mode_info)
        
        return frame
        
    def create_control_panel(self):
        """创建控制面板"""
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(frame)
        
        # 视频源选择
        source_layout = QHBoxLayout()
        source_label = QLabel("视频源:")
        source_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        self.source_input = QLineEdit()
        self.source_input.setPlaceholderText("输入视频文件路径或摄像头索引 (0, 1, ...)")
        
        self.browse_button = QPushButton("浏览...")
        self.browse_button.clicked.connect(self.browse_video_file)
        
        source_layout.addWidget(source_label)
        source_layout.addWidget(self.source_input)
        source_layout.addWidget(self.browse_button)
        
        # 控制按钮
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("开始检测")
        self.start_button.clicked.connect(self.start_detection)
        
        self.stop_button = QPushButton("停止检测")
        self.stop_button.clicked.connect(self.stop_detection)
        self.stop_button.setEnabled(False)
        
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addStretch()
        
        layout.addLayout(source_layout)
        layout.addLayout(button_layout)
        
        return frame
        
    def create_display_area(self):
        """创建显示区域"""
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(frame)
        
        # 视频显示标签
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setText("等待视频输入...")
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                background-color: #f9f9f9;
                color: #666;
                font-size: 16px;
            }
        """)
        
        # 使用滚动区域以便处理大图像
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.video_label)
        scroll_area.setWidgetResizable(True)
        scroll_area.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(scroll_area)
        
        return frame
        
    def create_status_panel(self):
        """创建状态面板"""
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(frame)
        
        # 状态标签
        status_label = QLabel("状态信息:")
        status_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        # 状态文本区域
        self.status_text = QTextEdit()
        self.status_text.setMaximumHeight(100)
        self.status_text.setReadOnly(True)
        
        layout.addWidget(status_label)
        layout.addWidget(self.status_text)
        
        return frame
        
    def on_mode_changed(self, button_id):
        """模式选择改变时的处理"""
        self.use_mode1 = (button_id == 1)
        self.update_mode_info()
        
    def update_mode_info(self):
        """更新模式说明信息"""
        if self.use_mode1:
            info = """模式1: 继承 QThread
• Worker 类直接继承 QThread
• 重写 run() 方法实现任务逻辑
• 线程生命周期与对象绑定
• 适合简单任务和快速开发"""
        else:
            info = """模式2: QObject + moveToThread
• Worker 类继承 QObject
• 使用 moveToThread() 将对象移动到线程中
• 通过信号槽机制控制任务执行
• 符合 Qt 设计理念，适合复杂应用"""
        
        self.mode_info.setText(info)
        
    def browse_video_file(self):
        """浏览视频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", 
            "视频文件 (*.mp4 *.avi *.mov *.mkv);;所有文件 (*)"
        )
        if file_path:
            self.source_input.setText(file_path)
            
    def start_detection(self):
        """开始检测"""
        video_source = self.source_input.text().strip()
        if not video_source:
            self.update_status("请输入视频源")
            return
            
        # 禁用/启用按钮
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.browse_button.setEnabled(False)
        self.source_input.setEnabled(False)
        self.mode1_radio.setEnabled(False)
        self.mode2_radio.setEnabled(False)
        
        # 根据选择的模式创建工作器
        if self.use_mode1:
            self.start_detection_mode1(video_source)
        else:
            self.start_detection_mode2(video_source)
            
    def start_detection_mode1(self, video_source):
        """
        使用模式1开始检测
        
        模式1的实现：直接创建并启动继承自 QThread 的工作器
        """
        self.update_status("使用模式1: 继承 QThread")
        
        # 创建并启动YOLO工作线程
        self.yolo_worker = YoloWorkerThread(
            "models/yolov4.cfg", 
            "models/yolov4.weights", 
            "models/coco.names"
        )
        self.yolo_worker.set_video_source(video_source)
        
        # 连接信号
        self.yolo_worker.processed_frame_signal.connect(self.update_video_display)
        self.yolo_worker.status_update_signal.connect(self.update_status)
        self.yolo_worker.error_signal.connect(self.handle_error)
        self.yolo_worker.finished.connect(self.on_detection_finished)
        
        # 启动线程 - 直接调用 start() 方法
        self.yolo_worker.start()
        
    def start_detection_mode2(self, video_source):
        """
        使用模式2开始检测
        
        模式2的实现：创建 QObject 工作器和独立线程，然后移动对象
        """
        self.update_status("使用模式2: QObject + moveToThread")
        
        # 创建独立的线程对象
        self.thread = QThread()
        
        # 创建 YOLO 工作器对象
        self.yolo_worker = YoloWorkerObject(
            "models/yolov4.cfg", 
            "models/yolov4.weights", 
            "models/coco.names"
        )
        self.yolo_worker.set_video_source(video_source)
        
        # 将工作器对象移动到线程中 - 这是模式2的关键步骤
        self.yolo_worker.moveToThread(self.thread)
        
        # 连接信号和槽 - 模式2需要更多的信号槽连接
        self.thread.started.connect(self.yolo_worker.run_task)
        self.yolo_worker.finished.connect(self.thread.quit)
        self.yolo_worker.finished.connect(self.yolo_worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        
        # 连接UI更新信号
        self.yolo_worker.processed_frame_signal.connect(self.update_video_display)
        self.yolo_worker.status_update_signal.connect(self.update_status)
        self.yolo_worker.error_signal.connect(self.handle_error)
        self.thread.finished.connect(self.on_detection_finished)
        
        # 启动线程
        self.thread.start()
            
    def stop_detection(self):
        """停止检测"""
        if self.use_mode1:
            # 模式1：直接调用工作器的 stop 方法
            if self.yolo_worker and self.yolo_worker.isRunning():
                self.yolo_worker.stop()
        else:
            # 模式2：调用工作器的 stop 方法，然后停止线程
            if self.yolo_worker:
                self.yolo_worker.stop()
            if self.thread and self.thread.isRunning():
                self.thread.quit()
                self.thread.wait()
            
    def update_video_display(self, pixmap):
        """更新视频显示"""
        # 缩放图像以适应标签
        scaled_pixmap = pixmap.scaled(
            self.video_label.size(), 
            Qt.KeepAspectRatio, 
            Qt.SmoothTransformation
        )
        self.video_label.setPixmap(scaled_pixmap)
        
    def update_status(self, message):
        """更新状态信息"""
        self.status_text.append(message)
        # 自动滚动到底部
        scrollbar = self.status_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
    def handle_error(self, error_message):
        """处理错误"""
        self.update_status(f"错误: {error_message}")
        self.on_detection_finished()
        
    def on_detection_finished(self):
        """检测完成后的清理工作"""
        # 启用/禁用按钮
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.browse_button.setEnabled(True)
        self.source_input.setEnabled(True)
        self.mode1_radio.setEnabled(True)
        self.mode2_radio.setEnabled(True)
        
        # 清理工作线程 - 两种模式的清理方式不同
        if self.use_mode1:
            # 模式1：清理工作器对象
            if self.yolo_worker:
                self.yolo_worker.deleteLater()
                self.yolo_worker = None
        else:
            # 模式2：清理工作器对象和线程对象
            if self.yolo_worker:
                self.yolo_worker.deleteLater()
                self.yolo_worker = None
            if self.thread:
                self.thread.deleteLater()
                self.thread = None
            
    def closeEvent(self, event):
        """关闭事件处理"""
        self.stop_detection()
        event.accept()

# ============================================================================
# 应用程序入口
# ============================================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用程序属性
    app.setApplicationName("YOLO 目标检测 - QThread 模式对比")
    app.setApplicationVersion("1.0")
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    # 启动事件循环
    sys.exit(app.exec_())