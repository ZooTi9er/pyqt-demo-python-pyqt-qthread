#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_13_Real_Time_System.py - 实时系统应用实验

本实验演示多线程在实时系统中的应用：
1. 实时数据采集系统
2. 高频传感器数据处理
3. 实时图表显示和更新
4. 数据缓存和缓冲管理
5. 低延迟信号处理

对应文档：pyqt_qthread_class.md 第七部分：企业级应用架构 (line 1461-1545)
"""

import sys
import time
import random
import threading
from typing import Dict, List, Optional, Any, Callable
from collections import deque
from dataclasses import dataclass
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QLineEdit, QSplitter, QComboBox, QLCDNumber)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QPainter, QColor, QPen
from PyQt5.QtChart import QChart, QChartView, QLineSeries, QValueAxis, QDateTimeAxis
from PyQt5.QtCore import QDateTime

@dataclass
class SensorData:
    """传感器数据"""
    sensor_id: str
    timestamp: float
    value: float
    unit: str
    quality: float  # 数据质量 0-1

@dataclass
class SystemMetrics:
    """系统指标"""
    cpu_usage: float
    memory_usage: float
    disk_io: float
    network_io: float
    timestamp: float

class DataAcquisitionWorker(QObject):
    """
    数据采集Worker - 模拟传感器数据采集
    """
    data_ready = pyqtSignal(SensorData)
    acquisition_status = pyqtSignal(str, float)  # (sensor_id, frequency)
    error_occurred = pyqtSignal(str, str)        # (sensor_id, error)

    def __init__(self, sensor_id: str, frequency: float = 10.0, noise_level: float = 0.1):
        super().__init__()
        self.sensor_id = sensor_id
        self.frequency = frequency  # Hz
        self.noise_level = noise_level
        self._is_running = False
        self._base_value = 50.0  # 基础值
        self._trend = 0.0  # 趋势

    @pyqtSlot()
    def start_acquisition(self):
        """开始数据采集"""
        self._is_running = True
        self.acquisition_status.emit(self.sensor_id, self.frequency)

        while self._is_running:
            try:
                # 生成传感器数据
                data = self._generate_sensor_data()
                self.data_ready.emit(data)

                # 控制采集频率
                time.sleep(1.0 / self.frequency)

            except Exception as e:
                self.error_occurred.emit(self.sensor_id, str(e))
                break

    def _generate_sensor_data(self) -> SensorData:
        """生成模拟传感器数据"""
        # 添加趋势变化
        self._trend += random.uniform(-0.1, 0.1)
        self._trend = max(-5, min(5, self._trend))  # 限制趋势范围

        # 生成基础值 + 趋势 + 噪声
        value = self._base_value + self._trend + random.uniform(-self.noise_level, self.noise_level) * 10

        # 添加周期性变化
        value += 5 * np.sin(time.time() * 0.5)

        # 计算数据质量（模拟信号质量）
        quality = max(0.7, min(1.0, 1.0 - abs(random.gauss(0, 0.1))))

        return SensorData(
            sensor_id=self.sensor_id,
            timestamp=time.time(),
            value=value,
            unit="°C",
            quality=quality
        )

    def stop_acquisition(self):
        """停止数据采集"""
        self._is_running = False

class DataProcessingWorker(QObject):
    """
    数据处理Worker - 实时数据处理
    """
    processed_data = pyqtSignal(str, dict)  # (processor_id, processed_result)
    processing_stats = pyqtSignal(str, dict)  # (processor_id, statistics)

    def __init__(self, processor_id: str, buffer_size: int = 100):
        super().__init__()
        self.processor_id = processor_id
        self.buffer_size = buffer_size
        self.data_buffer = deque(maxlen=buffer_size)
        self._mutex = QMutex()
        self._is_running = False

    @pyqtSlot(SensorData)
    def process_data(self, data: SensorData):
        """处理单个数据点"""
        with QMutexLocker(self._mutex):
            self.data_buffer.append(data)

            if len(self.data_buffer) >= 10:  # 每10个数据点处理一次
                self._analyze_data()

    def _analyze_data(self):
        """分析缓冲区数据"""
        if len(self.data_buffer) < 2:
            return

        # 提取数值
        values = [d.value for d in self.data_buffer]
        timestamps = [d.timestamp for d in self.data_buffer]
        qualities = [d.quality for d in self.data_buffer]

        # 计算统计指标
        current_value = values[-1]
        avg_value = np.mean(values)
        std_value = np.std(values)
        min_value = np.min(values)
        max_value = np.max(values)

        # 计算变化率
        if len(values) >= 2:
            change_rate = (values[-1] - values[-2]) / (timestamps[-1] - timestamps[-2])
        else:
            change_rate = 0

        # 计算平均质量
        avg_quality = np.mean(qualities)

        # 异常检测
        is_anomaly = abs(current_value - avg_value) > 2 * std_value

        processed_result = {
            'current_value': current_value,
            'avg_value': avg_value,
            'std_value': std_value,
            'min_value': min_value,
            'max_value': max_value,
            'change_rate': change_rate,
            'avg_quality': avg_quality,
            'is_anomaly': is_anomaly,
            'timestamp': time.time(),
            'buffer_size': len(self.data_buffer)
        }

        self.processed_data.emit(self.processor_id, processed_result)

        # 定期发送统计信息
        if random.random() < 0.1:  # 10%概率发送统计信息
            stats = {
                'processed_points': len(self.data_buffer),
                'avg_quality': avg_quality,
                'anomaly_count': sum(1 for i, v in enumerate(values) if abs(v - avg_value) > 2 * std_value),
                'data_rate': len(self.data_buffer) / (timestamps[-1] - timestamps[0]) if timestamps[-1] != timestamps[0] else 0
            }
            self.processing_stats.emit(self.processor_id, stats)

class RealTimeChart(QWidget):
    """
    实时图表组件
    """
    def __init__(self, title: str, max_points: int = 200):
        super().__init__()
        self.title = title
        self.max_points = max_points
        self.data_series = deque(maxlen=max_points)
        self.time_series = deque(maxlen=max_points)
        self.setMinimumHeight(200)

    def add_data_point(self, timestamp: float, value: float):
        """添加数据点"""
        self.data_series.append(value)
        self.time_series.append(timestamp)
        self.update()  # 触发重绘

    def paintEvent(self, event):
        """绘制图表"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # 设置画笔
        pen = QPen(QColor(0, 120, 215), 2)
        painter.setPen(pen)

        # 绘制背景
        painter.fillRect(self.rect(), QColor(240, 240, 240))

        # 绘制标题
        painter.drawText(10, 20, self.title)

        if len(self.data_series) < 2:
            return

        # 计算绘图区域
        margin = 40
        chart_rect = self.rect().adjusted(margin, 30, -margin, -margin)

        # 绘制坐标轴
        painter.drawLine(chart_rect.left(), chart_rect.bottom(),
                        chart_rect.right(), chart_rect.bottom())
        painter.drawLine(chart_rect.left(), chart_rect.top(),
                        chart_rect.left(), chart_rect.bottom())

        # 计算数据范围
        min_value = min(self.data_series)
        max_value = max(self.data_series)
        value_range = max_value - min_value if max_value != min_value else 1

        min_time = min(self.time_series)
        max_time = max(self.time_series)
        time_range = max_time - min_time if max_time != min_time else 1

        # 转换坐标并绘制数据线
        points = []
        for i, (timestamp, value) in enumerate(zip(self.time_series, self.data_series)):
            x = chart_rect.left() + (timestamp - min_time) / time_range * chart_rect.width()
            y = chart_rect.bottom() - (value - min_value) / value_range * chart_rect.height()
            points.append((x, y))

        # 绘制数据线
        if len(points) >= 2:
            for i in range(len(points) - 1):
                painter.drawLine(points[i][0], points[i][1], points[i+1][0], points[i+1][1])

        # 绘制刻度标签
        painter.setPen(QColor(0, 0, 0))
        painter.drawText(chart_rect.left() - 30, chart_rect.bottom() + 5, f"{min_value:.1f}")
        painter.drawText(chart_rect.left() - 30, chart_rect.top() + 5, f"{max_value:.1f}")

class SystemMonitorWorker(QObject):
    """
    系统监控Worker - 监控系统资源使用
    """
    system_metrics = pyqtSignal(SystemMetrics)

    def __init__(self, frequency: float = 1.0):
        super().__init__()
        self.frequency = frequency
        self._is_running = False

    @pyqtSlot()
    def start_monitoring(self):
        """开始系统监控"""
        self._is_running = True

        while self._is_running:
            try:
                import psutil

                # 获取系统指标
                cpu_usage = psutil.cpu_percent()
                memory = psutil.virtual_memory()
                disk_io = psutil.disk_io_counters()
                network_io = psutil.net_io_counters()

                metrics = SystemMetrics(
                    cpu_usage=cpu_usage,
                    memory_usage=memory.percent,
                    disk_io=disk_io.read_bytes + disk_io.write_bytes if disk_io else 0,
                    network_io=network_io.bytes_sent + network_io.bytes_recv if network_io else 0,
                    timestamp=time.time()
                )

                self.system_metrics.emit(metrics)

            except Exception as e:
                print(f"系统监控错误: {e}")

            time.sleep(1.0 / self.frequency)

    def stop_monitoring(self):
        """停止系统监控"""
        self._is_running = False

class RealTimeSystemWindow(QMainWindow):
    """
    实时系统演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_13: 实时系统应用实验")
        self.setGeometry(100, 100, 1600, 1000)

        # 数据管理
        self.acquisition_threads: Dict[str, QThread] = {}
        self.acquisition_workers: Dict[str, DataAcquisitionWorker] = {}
        self.processing_workers: Dict[str, DataProcessingWorker] = {}
        self.system_monitor_thread = None
        self.system_monitor_worker = None

        # 数据缓存
        self.sensor_data_cache: Dict[str, deque] = {}
        self.processed_data_cache: Dict[str, deque] = {}

        # 初始化UI
        self._setup_ui()

        # 设置定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_displays)
        self.update_timer.start(100)  # 100ms更新一次

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("实时系统应用实验")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：数据采集
        self._create_data_acquisition_tab(tab_widget)

        # 选项卡2：实时处理
        self._create_realtime_processing_tab(tab_widget)

        # 选项卡3：可视化监控
        self._create_visualization_tab(tab_widget)

        # 选项卡4：系统监控
        self._create_system_monitor_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("系统就绪")
        self.data_rate_label = QLabel("数据速率: 0 Hz")
        status_layout.addWidget(QLabel("状态:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(self.data_rate_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_data_acquisition_tab(self, parent):
        """创建数据采集选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 传感器配置
        sensor_group = QGroupBox("传感器配置")
        sensor_layout = QVBoxLayout()

        # 传感器列表
        self.sensor_table = QTableWidget()
        self.sensor_table.setColumnCount(5)
        self.sensor_table.setHorizontalHeaderLabels([
            "传感器ID", "频率(Hz)", "噪声水平", "状态", "操作"
        ])
        self.sensor_table.horizontalHeader().setStretchLastSection(True)

        # 添加默认传感器
        self._add_default_sensors()

        sensor_layout.addWidget(self.sensor_table)

        # 控制按钮
        control_layout = QHBoxLayout()
        self.add_sensor_button = QPushButton("添加传感器")
        self.start_all_button = QPushButton("启动所有")
        self.stop_all_button = QPushButton("停止所有")
        control_layout.addWidget(self.add_sensor_button)
        control_layout.addWidget(self.start_all_button)
        control_layout.addWidget(self.stop_all_button)
        control_layout.addStretch()

        sensor_layout.addLayout(control_layout)
        sensor_group.setLayout(sensor_layout)
        layout.addWidget(sensor_group)

        # 实时数据显示
        display_group = QGroupBox("实时数据显示")
        display_layout = QHBoxLayout()

        # 为每个传感器创建显示组件
        self.sensor_displays = {}
        for i in range(4):  # 最多显示4个传感器
            sensor_widget = QWidget()
            sensor_layout = QVBoxLayout()

            sensor_id_label = QLabel(f"传感器 {i+1}")
            sensor_id_label.setFont(QFont("Arial", 10, QFont.Bold))

            value_display = QLCDNumber()
            value_display.setDigitCount(6)
            value_display.setSegmentStyle(QLCDNumber.Flat)

            quality_label = QLabel("质量: --")
            timestamp_label = QLabel("时间: --")

            sensor_layout.addWidget(sensor_id_label)
            sensor_layout.addWidget(value_display)
            sensor_layout.addWidget(quality_label)
            sensor_layout.addWidget(timestamp_label)

            sensor_widget.setLayout(sensor_layout)
            display_layout.addWidget(sensor_widget)

            self.sensor_displays[f"sensor_{i+1}"] = {
                'id_label': sensor_id_label,
                'value_display': value_display,
                'quality_label': quality_label,
                'timestamp_label': timestamp_label
            }

        display_layout.addStretch()
        display_group.setLayout(display_layout)
        layout.addWidget(display_group)

        widget.setLayout(layout)
        parent.addTab(widget, "数据采集")

        # 连接信号
        self.add_sensor_button.clicked.connect(self._add_sensor)
        self.start_all_button.clicked.connect(self._start_all_acquisition)
        self.stop_all_button.clicked.connect(self._stop_all_acquisition)

    def _create_realtime_processing_tab(self, parent):
        """创建实时处理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 处理器配置
        processor_group = QGroupBox("数据处理器配置")
        processor_layout = QHBoxLayout()

        processor_layout.addWidget(QLabel("缓冲区大小:"))
        self.buffer_size_spin = QSpinBox()
        self.buffer_size_spin.setRange(10, 1000)
        self.buffer_size_spin.setValue(100)
        processor_layout.addWidget(self.buffer_size_spin)

        self.add_processor_button = QPushButton("添加处理器")
        processor_layout.addWidget(self.add_processor_button)
        processor_layout.addStretch()

        processor_group.setLayout(processor_layout)
        layout.addWidget(processor_group)

        # 处理结果表格
        result_group = QGroupBox("处理结果")
        result_layout = QVBoxLayout()
        self.processing_table = QTableWidget()
        self.processing_table.setColumnCount(8)
        self.processing_table.setHorizontalHeaderLabels([
            "处理器ID", "当前值", "平均值", "标准差", "变化率", "质量", "异常", "时间戳"
        ])
        self.processing_table.horizontalHeader().setStretchLastSection(True)
        result_layout.addWidget(self.processing_table)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        # 处理统计
        stats_group = QGroupBox("处理统计")
        stats_layout = QHBoxLayout()

        self.total_processed_label = QLabel("总处理: 0")
        self.anomaly_count_label = QLabel("异常数: 0")
        self.avg_quality_label = QLabel("平均质量: 0.0")
        self.processing_rate_label = QLabel("处理速率: 0 Hz")

        stats_layout.addWidget(self.total_processed_label)
        stats_layout.addWidget(self.anomaly_count_label)
        stats_layout.addWidget(self.avg_quality_label)
        stats_layout.addWidget(self.processing_rate_label)
        stats_layout.addStretch()

        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "实时处理")

        # 连接信号
        self.add_processor_button.clicked.connect(self._add_processor)

    def _create_visualization_tab(self, parent):
        """创建可视化监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 图表配置
        chart_config_layout = QHBoxLayout()
        chart_config_layout.addWidget(QLabel("图表点数:"))
        self.chart_points_spin = QSpinBox()
        self.chart_points_spin.setRange(50, 1000)
        self.chart_points_spin.setValue(200)
        chart_config_layout.addWidget(self.chart_points_spin)
        chart_config_layout.addStretch()

        layout.addLayout(chart_config_layout)

        # 创建实时图表
        self.charts = {}
        chart_names = ["温度传感器", "压力传感器", "流量传感器", "振动传感器"]

        for i, name in enumerate(chart_names):
            chart_group = QGroupBox(name)
            chart_layout = QVBoxLayout()
            chart = RealTimeChart(name, max_points=200)
            chart_layout.addWidget(chart)
            chart_group.setLayout(chart_layout)
            layout.addWidget(chart_group)

            self.charts[f"sensor_{i+1}"] = chart

        widget.setLayout(layout)
        parent.addTab(widget, "可视化监控")

    def _create_system_monitor_tab(self, parent):
        """创建系统监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 系统资源监控
        resource_group = QGroupBox("系统资源监控")
        resource_layout = QVBoxLayout()

        # CPU使用率
        cpu_layout = QHBoxLayout()
        cpu_layout.addWidget(QLabel("CPU使用率:"))
        self.cpu_progress = QProgressBar()
        self.cpu_progress.setRange(0, 100)
        cpu_layout.addWidget(self.cpu_progress)
        self.cpu_label = QLabel("0%")
        cpu_layout.addWidget(self.cpu_label)
        resource_layout.addLayout(cpu_layout)

        # 内存使用率
        memory_layout = QHBoxLayout()
        memory_layout.addWidget(QLabel("内存使用率:"))
        self.memory_progress = QProgressBar()
        self.memory_progress.setRange(0, 100)
        memory_layout.addWidget(self.memory_progress)
        self.memory_label = QLabel("0%")
        memory_layout.addWidget(self.memory_label)
        resource_layout.addLayout(memory_layout)

        resource_group.setLayout(resource_layout)
        layout.addWidget(resource_group)

        # 系统日志
        log_group = QGroupBox("系统日志")
        log_layout = QVBoxLayout()
        self.system_log = QTextEdit()
        self.system_log.setFont(QFont("Courier", 9))
        self.system_log.setMaximumHeight(200)
        log_layout.addWidget(self.system_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "系统监控")

    def _add_default_sensors(self):
        """添加默认传感器"""
        default_sensors = [
            ("温度传感器", 10.0, 0.5),
            ("压力传感器", 5.0, 0.3),
            ("流量传感器", 20.0, 0.8),
            ("振动传感器", 50.0, 1.0),
        ]

        for sensor_id, frequency, noise in default_sensors:
            row = self.sensor_table.rowCount()
            self.sensor_table.insertRow(row)

            self.sensor_table.setItem(row, 0, QTableWidgetItem(sensor_id))
            self.sensor_table.setItem(row, 1, QTableWidgetItem(str(frequency)))
            self.sensor_table.setItem(row, 2, QTableWidgetItem(str(noise)))
            self.sensor_table.setItem(row, 3, QTableWidgetItem("停止"))

            # 添加控制按钮
            button_widget = QWidget()
            button_layout = QHBoxLayout()
            button_layout.setContentsMargins(0, 0, 0, 0)

            start_button = QPushButton("启动")
            stop_button = QPushButton("停止")
            remove_button = QPushButton("移除")

            start_button.clicked.connect(lambda checked, sid=sensor_id: self._start_sensor(sid))
            stop_button.clicked.connect(lambda checked, sid=sensor_id: self._stop_sensor(sid))
            remove_button.clicked.connect(lambda checked, sid=sensor_id: self._remove_sensor(sid))

            button_layout.addWidget(start_button)
            button_layout.addWidget(stop_button)
            button_layout.addWidget(remove_button)

            button_widget.setLayout(button_layout)
            self.sensor_table.setCellWidget(row, 4, button_widget)

    def _add_sensor(self):
        """添加新传感器"""
        sensor_id = f"sensor_{self.sensor_table.rowCount() + 1}"
        frequency = 10.0
        noise = 0.5

        row = self.sensor_table.rowCount()
        self.sensor_table.insertRow(row)

        self.sensor_table.setItem(row, 0, QTableWidgetItem(sensor_id))
        self.sensor_table.setItem(row, 1, QTableWidgetItem(str(frequency)))
        self.sensor_table.setItem(row, 2, QTableWidgetItem(str(noise)))
        self.sensor_table.setItem(row, 3, QTableWidgetItem("停止"))

        # 添加控制按钮
        button_widget = QWidget()
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)

        start_button = QPushButton("启动")
        stop_button = QPushButton("停止")
        remove_button = QPushButton("移除")

        start_button.clicked.connect(lambda checked, sid=sensor_id: self._start_sensor(sid))
        stop_button.clicked.connect(lambda checked, sid=sensor_id: self._stop_sensor(sid))
        remove_button.clicked.connect(lambda checked, sid=sensor_id: self._remove_sensor(sid))

        button_layout.addWidget(start_button)
        button_layout.addWidget(stop_button)
        button_layout.addWidget(remove_button)

        button_widget.setLayout(button_layout)
        self.sensor_table.setCellWidget(row, 4, button_widget)

    def _start_sensor(self, sensor_id: str):
        """启动传感器"""
        if sensor_id in self.acquisition_threads:
            return  # 已经启动

        # 查找传感器配置
        frequency = 10.0
        noise = 0.5
        for row in range(self.sensor_table.rowCount()):
            if self.sensor_table.item(row, 0).text() == sensor_id:
                frequency = float(self.sensor_table.item(row, 1).text())
                noise = float(self.sensor_table.item(row, 2).text())
                break

        # 创建数据采集Worker和Thread
        worker = DataAcquisitionWorker(sensor_id, frequency, noise)
        thread = QThread()
        worker.moveToThread(thread)

        # 连接信号
        worker.data_ready.connect(self._on_sensor_data)
        worker.acquisition_status.connect(self._on_acquisition_status)
        worker.error_occurred.connect(self._on_sensor_error)

        thread.started.connect(worker.start_acquisition)

        # 保存引用
        self.acquisition_threads[sensor_id] = thread
        self.acquisition_workers[sensor_id] = worker

        # 创建数据缓存
        self.sensor_data_cache[sensor_id] = deque(maxlen=1000)

        # 创建数据处理Worker
        processing_worker = DataProcessingWorker(f"{sensor_id}_processor")
        worker.data_ready.connect(processing_worker.process_data)
        processing_worker.processed_data.connect(self._on_processed_data)
        processing_worker.processing_stats.connect(self._on_processing_stats)

        self.processing_workers[f"{sensor_id}_processor"] = processing_worker

        # 启动线程
        thread.start()

        # 更新表格状态
        self._update_sensor_status(sensor_id, "运行中")
        self._add_log(f"启动传感器: {sensor_id}")

    def _stop_sensor(self, sensor_id: str):
        """停止传感器"""
        if sensor_id in self.acquisition_workers:
            self.acquisition_workers[sensor_id].stop_acquisition()

        if sensor_id in self.acquisition_threads:
            thread = self.acquisition_threads[sensor_id]
            thread.quit()
            thread.wait(3000)
            del self.acquisition_threads[sensor_id]

        if sensor_id in self.acquisition_workers:
            del self.acquisition_workers[sensor_id]

        self._update_sensor_status(sensor_id, "已停止")
        self._add_log(f"停止传感器: {sensor_id}")

    def _remove_sensor(self, sensor_id: str):
        """移除传感器"""
        self._stop_sensor(sensor_id)

        # 从表格中移除
        for row in range(self.sensor_table.rowCount()):
            if self.sensor_table.item(row, 0).text() == sensor_id:
                self.sensor_table.removeRow(row)
                break

        # 清理缓存
        if sensor_id in self.sensor_data_cache:
            del self.sensor_data_cache[sensor_id]

        self._add_log(f"移除传感器: {sensor_id}")

    def _start_all_acquisition(self):
        """启动所有传感器"""
        for row in range(self.sensor_table.rowCount()):
            sensor_id = self.sensor_table.item(row, 0).text()
            if self.sensor_table.item(row, 3).text() == "停止":
                self._start_sensor(sensor_id)

    def _stop_all_acquisition(self):
        """停止所有传感器"""
        sensor_ids = list(self.acquisition_threads.keys())
        for sensor_id in sensor_ids:
            self._stop_sensor(sensor_id)

    def _add_processor(self):
        """添加数据处理器"""
        buffer_size = self.buffer_size_spin.value()
        processor_id = f"processor_{len(self.processing_workers) + 1}"

        worker = DataProcessingWorker(processor_id, buffer_size)
        worker.processed_data.connect(self._on_processed_data)
        worker.processing_stats.connect(self._on_processing_stats)

        self.processing_workers[processor_id] = worker
        self._add_log(f"添加数据处理器: {processor_id}")

    def _update_sensor_status(self, sensor_id: str, status: str):
        """更新传感器状态"""
        for row in range(self.sensor_table.rowCount()):
            if self.sensor_table.item(row, 0).text() == sensor_id:
                self.sensor_table.item(row, 3).setText(status)
                break

    def _on_sensor_data(self, data: SensorData):
        """传感器数据接收"""
        # 添加到缓存
        if data.sensor_id in self.sensor_data_cache:
            self.sensor_data_cache[data.sensor_id].append(data)

        # 更新显示
        if data.sensor_id in self.sensor_displays:
            display = self.sensor_displays[data.sensor_id]
            display['id_label'].setText(data.sensor_id)
            display['value_display'].display(f"{data.value:.2f}")
            display['quality_label'].setText(f"质量: {data.quality:.2f}")
            display['timestamp_label'].setText(f"时间: {time.strftime('%H:%M:%S')}")

        # 更新图表
        if data.sensor_id in self.charts:
            self.charts[data.sensor_id].add_data_point(data.timestamp, data.value)

    def _on_acquisition_status(self, sensor_id: str, frequency: float):
        """采集状态更新"""
        self.status_label.setText(f"传感器 {sensor_id} 运行中，频率: {frequency:.1f} Hz")

    def _on_sensor_error(self, sensor_id: str, error: str):
        """传感器错误"""
        self._add_log(f"传感器错误 {sensor_id}: {error}")

    def _on_processed_data(self, processor_id: str, result: dict):
        """处理结果接收"""
        # 更新处理表格
        row = self.processing_table.rowCount()
        if row >= 100:  # 限制表格行数
            self.processing_table.removeRow(0)
            row = 99

        self.processing_table.insertRow(row)
        self.processing_table.setItem(row, 0, QTableWidgetItem(processor_id))
        self.processing_table.setItem(row, 1, QTableWidgetItem(f"{result['current_value']:.2f}"))
        self.processing_table.setItem(row, 2, QTableWidgetItem(f"{result['avg_value']:.2f}"))
        self.processing_table.setItem(row, 3, QTableWidgetItem(f"{result['std_value']:.2f}"))
        self.processing_table.setItem(row, 4, QTableWidgetItem(f"{result['change_rate']:.2f}"))
        self.processing_table.setItem(row, 5, QTableWidgetItem(f"{result['avg_quality']:.2f}"))
        self.processing_table.setItem(row, 6, QTableWidgetItem("是" if result['is_anomaly'] else "否"))
        self.processing_table.setItem(row, 7, QTableWidgetItem(time.strftime('%H:%M:%S')))

        # 滚动到最新行
        self.processing_table.scrollToBottom()

    def _on_processing_stats(self, processor_id: str, stats: dict):
        """处理统计更新"""
        self.total_processed_label.setText(f"总处理: {stats['processed_points']}")
        self.anomaly_count_label.setText(f"异常数: {stats['anomaly_count']}")
        self.avg_quality_label.setText(f"平均质量: {stats['avg_quality']:.2f}")
        self.processing_rate_label.setText(f"处理速率: {stats['data_rate']:.1f} Hz")

    def _on_system_metrics(self, metrics: SystemMetrics):
        """系统指标更新"""
        self.cpu_progress.setValue(int(metrics.cpu_usage))
        self.cpu_label.setText(f"{metrics.cpu_usage:.1f}%")

        self.memory_progress.setValue(int(metrics.memory_usage))
        self.memory_label.setText(f"{metrics.memory_usage:.1f}%")

    def _update_displays(self):
        """定期更新显示"""
        # 计算数据速率
        total_data_points = sum(len(cache) for cache in self.sensor_data_cache.values())
        self.data_rate_label.setText(f"数据速率: {total_data_points} 点")

    def _add_log(self, message: str):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        log_message = f"[{timestamp}] {message}"
        self.system_log.append(log_message)

        # 自动滚动到底部
        scrollbar = self.system_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭时的清理"""
        # 停止所有传感器
        self._stop_all_acquisition()

        # 停止系统监控
        if self.system_monitor_worker:
            self.system_monitor_worker.stop_monitoring()

        if self.system_monitor_thread:
            self.system_monitor_thread.quit()
            self.system_monitor_thread.wait()

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = RealTimeSystemWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()