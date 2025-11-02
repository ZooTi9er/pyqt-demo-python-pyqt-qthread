"""
YOLO 目标检测应用程序 - QObject + moveToThread 模式

这个程序演示了使用 QObject + moveToThread 的 PyQt QThread 使用模式，
这是 Qt 推荐的线程使用方式，符合对象-线程分离的设计理念。

功能特性：
- 实时 YOLOv4 目标检测
- 支持视频文件和摄像头输入
- 使用 QObject + moveToThread 模式
- 完整的资源管理和错误处理
- 清晰的代码注释说明

作者: Kilo Code
日期: 2025-10-28
"""

import sys
import os
import time
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                            QLabel, QPushButton, QLineEdit, QFileDialog, QTextEdit, QFrame, QScrollArea)
from PyQt5.QtGui import QFont, QPixmap, QImage
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QObject

# ============================================================================
# YOLO 工作器类 - QObject + moveToThread 模式
# ============================================================================

class YoloWorkerObject(QObject):
    """
    YOLO 工作器类 - 使用 QObject + moveToThread 模式
    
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
    """
    
    # 定义信号 - 必须在类级别定义
    processed_frame_signal = pyqtSignal(QPixmap)
    status_update_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    finished = pyqtSignal()
    
    def __init__(self, model_cfg, model_weights, classes_file):
        """
        初始化 YOLO 工作器对象
        
        Args:
            model_cfg: 模型配置文件路径
            model_weights: 模型权重文件路径
            classes_file: 类别名称文件路径
        """
        super().__init__()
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
        """
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        return QPixmap.fromImage(qt_image)
    
    def run_task(self):
        """
        执行 YOLO 检测任务
        
        这是 QObject + moveToThread 模式的核心：任务逻辑在独立的方法中实现，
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
                time.sleep(0.03)  # 约30fps
                
        except Exception as e:
            self.error_signal.emit(f"处理过程中出错: {str(e)}")
        finally:
            if self.cap:
                self.cap.release()
            self.status_update_signal.emit("检测已停止")
            self.finished.emit()
    
    def stop(self):
        """停止检测"""
        self._running = False
        if self.cap:
            self.cap.release()

# ============================================================================
# 主窗口类 - 使用 QObject + moveToThread 模式
# ============================================================================

class MainWindow(QMainWindow):
    """
    主窗口类 - 使用 QObject + moveToThread 模式
    
    这个类展示了如何使用 QObject + moveToThread 模式来实现线程化的 YOLO 检测。
    """
    
    def __init__(self):
        super().__init__()
        self.yolo_worker = None
        self.thread = None
        self.init_ui()
        
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("YOLOv4 目标检测 - QObject + moveToThread 模式")
        self.setGeometry(100, 100, 1200, 900)
        
        # 创建中心部件和主布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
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
        """)
        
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
        
    def browse_video_file(self):
        """浏览视频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", 
            "视频文件 (*.mp4 *.avi *.mov *.mkv);;所有文件 (*)"
        )
        if file_path:
            self.source_input.setText(file_path)
            
    def start_detection(self):
        """开始检测 - 使用 QObject + moveToThread 模式"""
        video_source = self.source_input.text().strip()
        if not video_source:
            self.update_status("请输入视频源")
            return
            
        # 禁用/启用按钮
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.browse_button.setEnabled(False)
        self.source_input.setEnabled(False)
        
        self.update_status("使用 QObject + moveToThread 模式")
        
        # 创建独立的线程对象
        self.thread = QThread()
        
        # 创建 YOLO 工作器对象
        self.yolo_worker = YoloWorkerObject(
            "models/yolov4.cfg", 
            "models/yolov4.weights", 
            "models/coco.names"
        )
        self.yolo_worker.set_video_source(video_source)
        
        # 将工作器对象移动到线程中 - 这是 QObject + moveToThread 模式的关键步骤
        self.yolo_worker.moveToThread(self.thread)
        
        # 连接信号和槽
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
        
        # 清理工作线程和工作器对象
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
    app.setApplicationName("YOLO 目标检测 - QObject + moveToThread 模式")
    app.setApplicationVersion("1.0")
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    # 启动事件循环
    sys.exit(app.exec_())