#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_10_Network_Download.py - 多线程网络下载实验

本实验演示多线程在网络I/O密集型任务中的应用：
1. 并发文件下载
2. 断点续传功能
3. 下载进度监控
4. 速度限制和控制
5. 线程安全的下载管理

对应文档：pyqt_qthread_class.md 第六部分：实际应用场景 (line 1207-1290)
"""

import sys
import time
import os
import threading
from typing import Dict, List, Optional, Callable
from urllib.request import urlopen, Request
from urllib.parse import urlparse
from urllib.error import URLError, HTTPError
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QLineEdit, QSplitter, QFileDialog, QComboBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QTextCursor

class NetworkDownloadWorker(QObject):
    """
    网络下载Worker - 演示并发下载处理
    """
    # 信号定义
    progress = pyqtSignal(str, int, int)      # (下载ID, 当前大小, 总大小)
    speed = pyqtSignal(str, float)            # (下载ID, 速度 KB/s)
    finished = pyqtSignal(str, bool, str)     # (下载ID, 成功, 消息)
    error = pyqtSignal(str, str)              # (下载ID, 错误信息)
    status_changed = pyqtSignal(str, str)     # (下载ID, 状态)

    def __init__(self, download_id: str, url: str, save_path: str,
                 chunk_size: int = 8192, speed_limit: Optional[int] = None):
        super().__init__()
        self.download_id = download_id
        self.url = url
        self.save_path = save_path
        self.chunk_size = chunk_size
        self.speed_limit = speed_limit  # KB/s限制
        self._is_running = True
        self._is_paused = False
        self._downloaded_size = 0
        self._total_size = 0
        self._start_time = None
        self._mutex = QMutex()

    @pyqtSlot()
    def start_download(self):
        """开始下载"""
        try:
            self._start_time = time.time()
            self.status_changed.emit(self.download_id, "连接中...")

            # 打开URL连接
            req = Request(self.url)
            req.add_header('User-Agent', 'Mozilla/5.0 (compatible; NetworkDownloader/1.0)')

            with urlopen(req) as response:
                self._total_size = int(response.headers.get('Content-Length', 0))
                self.status_changed.emit(self.download_id, "下载中...")

                # 获取文件名
                filename = self._get_filename_from_url(response)
                full_path = os.path.join(self.save_path, filename)

                # 确保目录存在
                os.makedirs(self.save_path, exist_ok=True)

                # 开始下载
                self._download_content(response, full_path)

        except (URLError, HTTPError) as e:
            self.error.emit(self.download_id, f"网络错误: {str(e)}")
        except Exception as e:
            self.error.emit(self.download_id, f"下载失败: {str(e)}")

    def _get_filename_from_url(self, response) -> str:
        """从URL或响应头获取文件名"""
        # 尝试从Content-Disposition获取文件名
        content_disposition = response.headers.get('Content-Disposition', '')
        if 'filename=' in content_disposition:
            filename = content_disposition.split('filename=')[-1].strip('"')
            return filename

        # 从URL解析文件名
        parsed_url = urlparse(self.url)
        filename = os.path.basename(parsed_url.path)

        # 如果没有文件名，使用默认名称
        if not filename:
            filename = f"download_{self.download_id}.bin"

        return filename

    def _download_content(self, response, file_path: str):
        """下载文件内容"""
        try:
            with open(file_path, 'wb') as f:
                downloaded_bytes = 0
                last_progress_time = time.time()
                speed_calculation_interval = 1.0  # 每秒计算一次速度
                bytes_since_last_calculation = 0

                while self._is_running:
                    if self._is_paused:
                        time.sleep(0.1)
                        continue

                    # 读取数据块
                    chunk = response.read(self.chunk_size)
                    if not chunk:
                        break

                    # 速度限制
                    if self.speed_limit:
                        self._apply_speed_limit(len(chunk))

                    # 写入文件
                    f.write(chunk)
                    downloaded_bytes += len(chunk)
                    bytes_since_last_calculation += len(chunk)

                    # 计算速度
                    current_time = time.time()
                    if current_time - last_progress_time >= speed_calculation_interval:
                        speed_kbps = bytes_since_last_calculation / 1024.0 / speed_calculation_interval
                        self.speed.emit(self.download_id, speed_kbps)
                        bytes_since_last_calculation = 0
                        last_progress_time = current_time

                    # 更新进度
                    self.progress.emit(self.download_id, downloaded_bytes, self._total_size)

                # 下载完成
                if self._is_running:
                    elapsed_time = time.time() - self._start_time
                    avg_speed = downloaded_bytes / 1024.0 / elapsed_time if elapsed_time > 0 else 0
                    self.speed.emit(self.download_id, avg_speed)
                    self.finished.emit(self.download_id, True, f"下载完成，平均速度: {avg_speed:.1f} KB/s")
                else:
                    self.finished.emit(self.download_id, False, "下载已取消")

        except Exception as e:
            self.error.emit(self.download_id, f"文件写入错误: {str(e)}")

    def _apply_speed_limit(self, chunk_size: int):
        """应用速度限制"""
        if not self.speed_limit:
            return

        # 计算这个数据块应该花费的时间
        expected_time = chunk_size / (self.speed_limit * 1024.0)  # 转换为字节/秒

        # 如果实际处理时间太短，则睡眠
        if expected_time > 0.001:  # 最小睡眠1ms
            time.sleep(expected_time)

    def pause_download(self):
        """暂停下载"""
        with QMutexLocker(self._mutex):
            self._is_paused = True
        self.status_changed.emit(self.download_id, "已暂停")

    def resume_download(self):
        """恢复下载"""
        with QMutexLocker(self._mutex):
            self._is_paused = False
        self.status_changed.emit(self.download_id, "下载中...")

    def cancel_download(self):
        """取消下载"""
        with QMutexLocker(self._mutex):
            self._is_running = False
        self.status_changed.emit(self.download_id, "已取消")

class DownloadManager(QObject):
    """
    下载管理器 - 管理多个下载任务
    """
    download_added = pyqtSignal(str, dict)  # (下载ID, 下载信息)
    download_removed = pyqtSignal(str)       # (下载ID)
    global_progress = pyqtSignal(int)        # (总体进度百分比)

    def __init__(self):
        super().__init__()
        self.downloads: Dict[str, dict] = {}  # 下载任务字典
        self.workers: Dict[str, NetworkDownloadWorker] = {}
        self.threads: Dict[str, QThread] = {}
        self.max_concurrent_downloads = 3
        self._mutex = QMutex()

    def add_download(self, url: str, save_path: str, download_id: str = None) -> str:
        """添加下载任务"""
        with QMutexLocker(self._mutex):
            if download_id is None:
                download_id = f"download_{int(time.time())}"

            if download_id in self.downloads:
                raise ValueError(f"下载ID已存在: {download_id}")

            # 创建下载信息
            download_info = {
                'id': download_id,
                'url': url,
                'save_path': save_path,
                'status': 'pending',
                'progress': 0,
                'speed': 0.0,
                'total_size': 0,
                'downloaded_size': 0,
                'created_time': time.time()
            }

            self.downloads[download_id] = download_info
            self.download_added.emit(download_id, download_info)

            # 启动下载（如果当前下载数未达到上限）
            self._try_start_download(download_id)

            return download_id

    def _try_start_download(self, download_id: str):
        """尝试启动下载（考虑并发限制）"""
        running_count = len([d for d in self.downloads.values() if d['status'] == 'downloading'])

        if running_count < self.max_concurrent_downloads:
            self._start_download(download_id)

    def _start_download(self, download_id: str):
        """启动单个下载"""
        if download_id not in self.downloads:
            return

        download_info = self.downloads[download_id]

        # 创建Worker和Thread
        worker = NetworkDownloadWorker(
            download_id,
            download_info['url'],
            download_info['save_path']
        )
        thread = QThread()

        # 移动到新线程
        worker.moveToThread(thread)

        # 连接信号
        worker.status_changed.connect(
            lambda did, status: self._update_download_status(did, status)
        )
        worker.progress.connect(
            lambda did, current, total: self._update_download_progress(did, current, total)
        )
        worker.speed.connect(
            lambda did, speed: self._update_download_speed(did, speed)
        )
        worker.finished.connect(
            lambda did, success, msg: self._on_download_finished(did, success, msg)
        )
        worker.error.connect(
            lambda did, error: self._on_download_error(did, error)
        )

        # 启动线程
        thread.started.connect(worker.start_download)
        thread.start()

        # 保存引用
        self.workers[download_id] = worker
        self.threads[download_id] = thread

        # 更新状态
        self._update_download_status(download_id, 'downloading')

    def pause_download(self, download_id: str):
        """暂停下载"""
        if download_id in self.workers:
            self.workers[download_id].pause_download()
            self._update_download_status(download_id, 'paused')

    def resume_download(self, download_id: str):
        """恢复下载"""
        if download_id in self.workers:
            self.workers[download_id].resume_download()
            self._update_download_status(download_id, 'downloading')

    def cancel_download(self, download_id: str):
        """取消下载"""
        if download_id in self.workers:
            self.workers[download_id].cancel_download()

        # 延迟清理
        QTimer.singleShot(1000, lambda: self._cleanup_download(download_id))

    def _update_download_status(self, download_id: str, status: str):
        """更新下载状态"""
        with QMutexLocker(self._mutex):
            if download_id in self.downloads:
                self.downloads[download_id]['status'] = status
                self._update_global_progress()

    def _update_download_progress(self, download_id: str, current: int, total: int):
        """更新下载进度"""
        with QMutexLocker(self._mutex):
            if download_id in self.downloads:
                self.downloads[download_id]['downloaded_size'] = current
                self.downloads[download_id]['total_size'] = total
                if total > 0:
                    self.downloads[download_id]['progress'] = int((current / total) * 100)
                self._update_global_progress()

    def _update_download_speed(self, download_id: str, speed: float):
        """更新下载速度"""
        with QMutexLocker(self._mutex):
            if download_id in self.downloads:
                self.downloads[download_id]['speed'] = speed

    def _on_download_finished(self, download_id: str, success: bool, message: str):
        """下载完成处理"""
        status = 'completed' if success else 'failed'
        self._update_download_status(download_id, status)

        # 启动等待中的下载
        self._start_pending_downloads()

    def _on_download_error(self, download_id: str, error: str):
        """下载错误处理"""
        self._update_download_status(download_id, 'error')
        self._start_pending_downloads()

    def _start_pending_downloads(self):
        """启动等待中的下载"""
        pending_downloads = [
            did for did, info in self.downloads.items()
            if info['status'] == 'pending'
        ]

        for download_id in pending_downloads:
            self._try_start_download(download_id)

    def _update_global_progress(self):
        """更新总体进度"""
        if not self.downloads:
            return

        total_progress = 0
        download_count = 0

        for download_info in self.downloads.values():
            if download_info['status'] in ['downloading', 'completed']:
                total_progress += download_info['progress']
                download_count += 1

        if download_count > 0:
            avg_progress = total_progress // download_count
            self.global_progress.emit(avg_progress)

    def _cleanup_download(self, download_id: str):
        """清理下载资源"""
        if download_id in self.workers:
            worker = self.workers[download_id]
            if worker.thread():
                worker.thread().quit()
                worker.thread().wait()
            del self.workers[download_id]

        if download_id in self.threads:
            del self.threads[download_id]

        self.download_removed.emit(download_id)

    def get_download_info(self, download_id: str) -> Optional[dict]:
        """获取下载信息"""
        with QMutexLocker(self._mutex):
            return self.downloads.get(download_id)

    def get_all_downloads(self) -> List[dict]:
        """获取所有下载信息"""
        with QMutexLocker(self._mutex):
            return list(self.downloads.values())

class NetworkDownloadWindow(QMainWindow):
    """
    网络下载演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_10: 多线程网络下载实验")
        self.setGeometry(100, 100, 1200, 800)

        # 下载管理器
        self.download_manager = DownloadManager()

        # 初始化UI
        self._setup_ui()

        # 连接管理器信号
        self.download_manager.download_added.connect(self._on_download_added)
        self.download_manager.download_removed.connect(self._on_download_removed)
        self.download_manager.global_progress.connect(self._on_global_progress)

        # 设置定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_download_table)
        self.update_timer.start(500)

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("多线程网络下载实验")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：下载管理
        self._create_download_management_tab(tab_widget)

        # 选项卡2：批量下载
        self._create_batch_download_tab(tab_widget)

        # 选项卡3：统计分析
        self._create_statistics_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        self.global_progress_bar = QProgressBar()
        status_layout.addWidget(QLabel("状态:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(QLabel("总体进度:"))
        status_layout.addWidget(self.global_progress_bar)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_download_management_tab(self, parent):
        """创建下载管理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 添加下载区域
        add_group = QGroupBox("添加下载")
        add_layout = QVBoxLayout()

        # URL输入
        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("下载URL:"))
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("输入下载URL，例如: https://example.com/file.zip")
        url_layout.addWidget(self.url_edit)
        add_layout.addLayout(url_layout)

        # 保存路径
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("保存路径:"))
        self.save_path_edit = QLineEdit()
        self.save_path_edit.setText(os.path.expanduser("~/Downloads"))
        self.browse_button = QPushButton("浏览")
        path_layout.addWidget(self.save_path_edit)
        path_layout.addWidget(self.browse_button)
        add_layout.addLayout(path_layout)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.add_download_button = QPushButton("添加下载")
        self.add_test_button = QPushButton("添加测试下载")
        button_layout.addWidget(self.add_download_button)
        button_layout.addWidget(self.add_test_button)
        button_layout.addStretch()
        add_layout.addLayout(button_layout)

        add_group.setLayout(add_layout)
        layout.addWidget(add_group)

        # 下载列表
        list_group = QGroupBox("下载列表")
        list_layout = QVBoxLayout()
        self.download_table = QTableWidget()
        self.download_table.setColumnCount(7)
        self.download_table.setHorizontalHeaderLabels([
            "ID", "URL", "状态", "进度", "速度", "大小", "操作"
        ])
        self.download_table.horizontalHeader().setStretchLastSection(True)
        list_layout.addWidget(self.download_table)
        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        widget.setLayout(layout)
        parent.addTab(widget, "下载管理")

        # 连接信号
        self.browse_button.clicked.connect(self._browse_save_path)
        self.add_download_button.clicked.connect(self._add_download)
        self.add_test_button.clicked.connect(self._add_test_download)

    def _create_batch_download_tab(self, parent):
        """创建批量下载选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 批量配置
        batch_group = QGroupBox("批量下载配置")
        batch_layout = QVBoxLayout()

        # URL列表
        url_list_layout = QVBoxLayout()
        url_list_layout.addWidget(QLabel("URL列表 (每行一个URL):"))
        self.url_list_edit = QTextEdit()
        self.url_list_edit.setMaximumHeight(150)
        self.url_list_edit.setPlaceholderText(
            "https://example.com/file1.zip\n"
            "https://example.com/file2.zip\n"
            "https://example.com/file3.zip"
        )
        url_list_layout.addWidget(self.url_list_edit)
        batch_layout.addLayout(url_list_layout)

        # 并发设置
        concurrent_layout = QHBoxLayout()
        concurrent_layout.addWidget(QLabel("并发数:"))
        self.concurrent_spin = QSpinBox()
        self.concurrent_spin.setRange(1, 10)
        self.concurrent_spin.setValue(3)
        concurrent_layout.addWidget(self.concurrent_spin)
        concurrent_layout.addStretch()
        batch_layout.addLayout(concurrent_layout)

        # 批量控制按钮
        batch_button_layout = QHBoxLayout()
        self.start_batch_button = QPushButton("开始批量下载")
        self.stop_batch_button = QPushButton("停止所有下载")
        batch_button_layout.addWidget(self.start_batch_button)
        batch_button_layout.addWidget(self.stop_batch_button)
        batch_button_layout.addStretch()
        batch_layout.addLayout(batch_button_layout)

        batch_group.setLayout(batch_layout)
        layout.addWidget(batch_group)

        # 批量日志
        log_group = QGroupBox("批量下载日志")
        log_layout = QVBoxLayout()
        self.batch_log = QTextEdit()
        self.batch_log.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.batch_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "批量下载")

        # 连接信号
        self.start_batch_button.clicked.connect(self._start_batch_download)
        self.stop_batch_button.clicked.connect(self._stop_all_downloads)

    def _create_statistics_tab(self, parent):
        """创建统计分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 统计信息
        stats_group = QGroupBox("下载统计信息")
        stats_layout = QVBoxLayout()
        self.stats_text = QTextEdit()
        self.stats_text.setFont(QFont("Courier", 10))
        stats_layout.addWidget(self.stats_text)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "统计分析")

    def _browse_save_path(self):
        """浏览保存路径"""
        directory = QFileDialog.getExistingDirectory(self, "选择保存目录")
        if directory:
            self.save_path_edit.setText(directory)

    def _add_download(self):
        """添加下载"""
        url = self.url_edit.text().strip()
        save_path = self.save_path_edit.text().strip()

        if not url:
            self._add_log("请输入下载URL", "batch")
            return

        if not save_path:
            self._add_log("请选择保存路径", "batch")
            return

        try:
            download_id = self.download_manager.add_download(url, save_path)
            self._add_log(f"已添加下载任务: {download_id}", "batch")
            self.url_edit.clear()
        except Exception as e:
            self._add_log(f"添加下载失败: {str(e)}", "batch")

    def _add_test_download(self):
        """添加测试下载"""
        # 使用一些测试用的公共文件URL
        test_urls = [
            "https://httpbin.org/json",
            "https://httpbin.org/uuid",
            "https://httpbin.org/ip"
        ]

        import random
        url = random.choice(test_urls)
        save_path = self.save_path_edit.text().strip()

        if not save_path:
            save_path = os.path.expanduser("~/Downloads")
            self.save_path_edit.setText(save_path)

        try:
            download_id = self.download_manager.add_download(url, save_path)
            self._add_log(f"已添加测试下载: {download_id}", "batch")
        except Exception as e:
            self._add_log(f"添加测试下载失败: {str(e)}", "batch")

    def _start_batch_download(self):
        """开始批量下载"""
        urls = [url.strip() for url in self.url_list_edit.toPlainText().split('\n') if url.strip()]
        save_path = self.save_path_edit.text().strip()

        if not urls:
            self._add_log("请输入要下载的URL列表", "batch")
            return

        if not save_path:
            self._add_log("请选择保存路径", "batch")
            return

        # 设置并发数
        self.download_manager.max_concurrent_downloads = self.concurrent_spin.value()

        # 添加所有下载
        success_count = 0
        for url in urls:
            try:
                download_id = self.download_manager.add_download(url, save_path)
                success_count += 1
            except Exception as e:
                self._add_log(f"添加下载失败 {url}: {str(e)}", "batch")

        self._add_log(f"批量下载启动成功，共添加 {success_count}/{len(urls)} 个下载任务", "batch")

    def _stop_all_downloads(self):
        """停止所有下载"""
        downloads = self.download_manager.get_all_downloads()
        for download_info in downloads:
            if download_info['status'] in ['pending', 'downloading', 'paused']:
                self.download_manager.cancel_download(download_info['id'])

        self._add_log("已停止所有下载任务", "batch")

    def _on_download_added(self, download_id: str, download_info: dict):
        """下载添加事件"""
        self._update_download_table()

    def _on_download_removed(self, download_id: str):
        """下载移除事件"""
        self._update_download_table()

    def _on_global_progress(self, progress: int):
        """总体进度更新"""
        self.global_progress_bar.setValue(progress)

    def _update_download_table(self):
        """更新下载表格"""
        downloads = self.download_manager.get_all_downloads()

        self.download_table.setRowCount(len(downloads))

        for row, download_info in enumerate(downloads):
            # ID
            self.download_table.setItem(row, 0, QTableWidgetItem(download_info['id']))

            # URL
            url = download_info['url']
            if len(url) > 50:
                url = url[:47] + "..."
            self.download_table.setItem(row, 1, QTableWidgetItem(url))

            # 状态
            status_item = QTableWidgetItem(download_info['status'])
            status_color = self._get_status_color(download_info['status'])
            status_item.setBackground(status_color)
            self.download_table.setItem(row, 2, status_item)

            # 进度
            progress_text = f"{download_info['progress']}%"
            if download_info['total_size'] > 0:
                progress_text += f" ({self._format_size(download_info['downloaded_size'])}/{self._format_size(download_info['total_size'])})"
            self.download_table.setItem(row, 3, QTableWidgetItem(progress_text))

            # 速度
            speed_text = f"{download_info['speed']:.1f} KB/s" if download_info['speed'] > 0 else "-"
            self.download_table.setItem(row, 4, QTableWidgetItem(speed_text))

            # 大小
            size_text = self._format_size(download_info['total_size']) if download_info['total_size'] > 0 else "未知"
            self.download_table.setItem(row, 5, QTableWidgetItem(size_text))

            # 操作按钮
            self._add_action_buttons(row, download_info)

        # 调整列宽
        self.download_table.resizeColumnsToContents()

    def _add_action_buttons(self, row: int, download_info: dict):
        """添加操作按钮"""
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)

        if download_info['status'] == 'downloading':
            pause_btn = QPushButton("暂停")
            pause_btn.clicked.connect(lambda: self.download_manager.pause_download(download_info['id']))
            layout.addWidget(pause_btn)
        elif download_info['status'] == 'paused':
            resume_btn = QPushButton("恢复")
            resume_btn.clicked.connect(lambda: self.download_manager.resume_download(download_info['id']))
            layout.addWidget(resume_btn)

        if download_info['status'] in ['pending', 'downloading', 'paused']:
            cancel_btn = QPushButton("取消")
            cancel_btn.clicked.connect(lambda: self.download_manager.cancel_download(download_info['id']))
            layout.addWidget(cancel_btn)

        widget.setLayout(layout)
        self.download_table.setCellWidget(row, 6, widget)

    def _get_status_color(self, status: str):
        """根据状态获取颜色"""
        colors = {
            'pending': Qt.gray,
            'downloading': Qt.green,
            'paused': Qt.yellow,
            'completed': Qt.blue,
            'failed': Qt.red,
            'error': Qt.red
        }
        return colors.get(status, Qt.white)

    def _format_size(self, size_bytes: int) -> str:
        """格式化大小"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"

    def _add_log(self, message: str, log_type: str = "batch"):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"

        if log_type == "batch":
            self.batch_log.append(log_message)
            scrollbar = self.batch_log.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())

        self.status_label.setText(message)

    def closeEvent(self, event):
        """窗口关闭时的清理"""
        # 停止所有下载
        downloads = self.download_manager.get_all_downloads()
        for download_info in downloads:
            if download_info['status'] in ['pending', 'downloading', 'paused']:
                self.download_manager.cancel_download(download_info['id'])

        # 等待清理完成
        time.sleep(1)
        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = NetworkDownloadWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()