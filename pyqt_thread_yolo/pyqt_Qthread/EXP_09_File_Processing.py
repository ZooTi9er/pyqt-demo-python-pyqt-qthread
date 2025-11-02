#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_09_File_Processing.py - 多线程文件处理实验

本实验演示多线程在文件I/O密集型任务中的应用：
1. 批量文件读取和处理
2. 多线程目录扫描
3. 文件内容分析和统计
4. 大文件分块处理
5. 线程安全的进度报告

对应文档：pyqt_qthread_class.md 第六部分：实际应用场景 (line 1121-1206)
"""

import os
import sys
import time
import threading
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QFileDialog, QLineEdit, QSplitter, QTreeWidget,
                            QTreeWidgetItem)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QFileInfo
from PyQt5.QtGui import QFont, QTextCursor

class FileProcessorWorker(QObject):
    """
    文件处理Worker - 演示文件I/O操作的多线程处理
    """
    # 信号定义
    progress = pyqtSignal(int, int)         # (当前进度, 总数)
    file_processed = pyqtSignal(str, dict)  # (文件路径, 处理结果)
    finished = pyqtSignal(list)             # (处理结果汇总)
    error = pyqtSignal(str, str)           # (文件路径, 错误信息)
    status_update = pyqtSignal(str)         # (状态更新)

    def __init__(self, target_directory: str, file_patterns: List[str] = None):
        super().__init__()
        self.target_directory = target_directory
        self.file_patterns = file_patterns or ['*.txt', '*.py', '*.md']
        self._is_running = True
        self._processed_files = []
        self._start_time = None

    @pyqtSlot()
    def start_processing(self):
        """开始文件处理"""
        try:
            self._start_time = time.time()
            self.status_update.emit(f"开始扫描目录: {self.target_directory}")

            # 扫描文件
            files_to_process = self._scan_files()
            total_files = len(files_to_process)

            if total_files == 0:
                self.status_update.emit("未找到符合条件的文件")
                self.finished.emit([])
                return

            self.status_update.emit(f"找到 {total_files} 个文件，开始处理...")

            # 处理文件
            results = []
            for index, file_path in enumerate(files_to_process):
                if not self._is_running:
                    break

                try:
                    result = self._process_single_file(file_path)
                    results.append(result)
                    self.file_processed.emit(file_path, result)

                    # 更新进度
                    progress = int(((index + 1) / total_files) * 100)
                    self.progress.emit(index + 1, total_files)

                except Exception as e:
                    self.error.emit(file_path, str(e))

            # 完成处理
            elapsed_time = time.time() - self._start_time
            self.status_update.emit(f"处理完成！耗时: {elapsed_time:.2f}秒")
            self.finished.emit(results)

        except Exception as e:
            self.error.emit("系统错误", str(e))

    def _scan_files(self) -> List[str]:
        """扫描目标目录，返回符合条件的文件列表"""
        files = []
        target_path = Path(self.target_directory)

        if not target_path.exists():
            raise ValueError(f"目录不存在: {self.target_directory}")

        # 递归扫描文件
        for pattern in self.file_patterns:
            files.extend(target_path.rglob(pattern))

        # 转换为字符串路径并排序
        return sorted([str(f) for f in files])

    def _process_single_file(self, file_path: str) -> dict:
        """处理单个文件"""
        file_info = {
            'path': file_path,
            'name': os.path.basename(file_path),
            'size': 0,
            'lines': 0,
            'words': 0,
            'chars': 0,
            'encoding': 'unknown',
            'file_type': os.path.splitext(file_path)[1],
            'modified_time': 0,
            'content_preview': ''
        }

        try:
            # 获取文件基本信息
            stat = os.stat(file_path)
            file_info['size'] = stat.st_size
            file_info['modified_time'] = stat.st_mtime

            # 尝试读取文件内容
            if file_info['size'] < 10 * 1024 * 1024:  # 限制文件大小为10MB
                content = self._read_file_safely(file_path)
                if content:
                    file_info.update(self._analyze_content(content))
                    file_info['content_preview'] = content[:200] + '...' if len(content) > 200 else content

        except Exception as e:
            file_info['error'] = str(e)

        return file_info

    def _read_file_safely(self, file_path: str) -> Optional[str]:
        """安全读取文件内容，尝试不同编码"""
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                    self._last_encoding = encoding
                    return content
            except UnicodeDecodeError:
                continue
            except Exception:
                break

        return None

    def _analyze_content(self, content: str) -> dict:
        """分析文件内容"""
        return {
            'lines': len(content.splitlines()),
            'words': len(content.split()),
            'chars': len(content),
            'encoding': getattr(self, '_last_encoding', 'utf-8')
        }

    def stop(self):
        """停止处理"""
        self._is_running = False

class BatchFileWorker(QObject):
    """
    批量文件处理Worker - 演示并发文件处理
    """
    progress = pyqtSignal(int, int)
    batch_finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, file_list: List[str], operation_type: str = 'copy'):
        super().__init__()
        self.file_list = file_list
        self.operation_type = operation_type
        self._is_running = True

    @pyqtSlot()
    def process_batch(self):
        """批量处理文件"""
        try:
            results = []
            total_files = len(self.file_list)

            for i, file_path in enumerate(self.file_list):
                if not self._is_running:
                    break

                # 模拟文件操作
                time.sleep(0.01)  # 模拟I/O延迟

                result = {
                    'file': file_path,
                    'operation': self.operation_type,
                    'status': 'success',
                    'timestamp': time.time()
                }
                results.append(result)

                self.progress.emit(i + 1, total_files)

            self.batch_finished.emit(results)

        except Exception as e:
            self.error.emit(f"批量处理失败: {str(e)}")

    def stop(self):
        self._is_running = False

class FileProcessingWindow(QMainWindow):
    """
    文件处理演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_09: 多线程文件处理实验")
        self.setGeometry(100, 100, 1400, 900)

        # Worker管理
        self.current_worker = None
        self.current_thread = None

        # 初始化UI
        self._setup_ui()

        # 设置定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_statistics)
        self.update_timer.start(500)

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("多线程文件处理实验")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：目录扫描
        self._create_directory_scan_tab(tab_widget)

        # 选项卡2：批量处理
        self._create_batch_processing_tab(tab_widget)

        # 选项卡3：统计分析
        self._create_analysis_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        self.progress_bar = QProgressBar()
        status_layout.addWidget(QLabel("状态:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(QLabel("进度:"))
        status_layout.addWidget(self.progress_bar)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_directory_scan_tab(self, parent):
        """创建目录扫描选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 目录选择区域
        dir_group = QGroupBox("目录选择")
        dir_layout = QHBoxLayout()

        self.dir_path_edit = QLineEdit()
        self.dir_path_edit.setPlaceholderText("选择要扫描的目录...")
        self.browse_button = QPushButton("浏览")
        self.scan_button = QPushButton("开始扫描")

        dir_layout.addWidget(QLabel("目标目录:"))
        dir_layout.addWidget(self.dir_path_edit)
        dir_layout.addWidget(self.browse_button)
        dir_layout.addWidget(self.scan_button)
        dir_group.setLayout(dir_layout)
        layout.addWidget(dir_group)

        # 扫描配置
        config_group = QGroupBox("扫描配置")
        config_layout = QHBoxLayout()

        config_layout.addWidget(QLabel("文件类型:"))
        self.txt_checkbox = QCheckBox("TXT")
        self.txt_checkbox.setChecked(True)
        self.py_checkbox = QCheckBox("Python")
        self.py_checkbox.setChecked(True)
        self.md_checkbox = QCheckBox("Markdown")
        self.md_checkbox.setChecked(True)

        config_layout.addWidget(self.txt_checkbox)
        config_layout.addWidget(self.py_checkbox)
        config_layout.addWidget(self.md_checkbox)
        config_layout.addStretch()

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 分割器
        splitter = QSplitter(Qt.Vertical)

        # 文件列表
        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabels(["文件名", "大小", "类型", "修改时间"])
        splitter.addWidget(self.file_tree)

        # 处理日志
        self.scan_log = QTextEdit()
        self.scan_log.setFont(QFont("Courier", 9))
        self.scan_log.setMaximumHeight(200)
        splitter.addWidget(self.scan_log)

        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter)

        widget.setLayout(layout)
        parent.addTab(widget, "目录扫描")

        # 连接信号
        self.browse_button.clicked.connect(self._browse_directory)
        self.scan_button.clicked.connect(self._start_directory_scan)
        self.file_tree.itemClicked.connect(self._on_file_selected)

    def _create_batch_processing_tab(self, parent):
        """创建批量处理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 批量操作配置
        batch_group = QGroupBox("批量操作")
        batch_layout = QVBoxLayout()

        # 文件列表显示
        file_list_layout = QHBoxLayout()
        file_list_layout.addWidget(QLabel("选中文件:"))
        self.selected_files_label = QLabel("0 个文件")
        file_list_layout.addWidget(self.selected_files_label)
        file_list_layout.addStretch()

        batch_layout.addLayout(file_list_layout)

        # 操作按钮
        button_layout = QHBoxLayout()
        self.copy_button = QPushButton("复制操作")
        self.move_button = QPushButton("移动操作")
        self.rename_button = QPushButton("重命名操作")
        self.delete_button = QPushButton("删除操作")

        button_layout.addWidget(self.copy_button)
        button_layout.addWidget(self.move_button)
        button_layout.addWidget(self.rename_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()

        batch_layout.addLayout(button_layout)
        batch_group.setLayout(batch_layout)
        layout.addWidget(batch_group)

        # 批量处理日志
        log_group = QGroupBox("处理日志")
        log_layout = QVBoxLayout()
        self.batch_log = QTextEdit()
        self.batch_log.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.batch_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "批量处理")

        # 连接信号
        self.copy_button.clicked.connect(lambda: self._start_batch_processing('copy'))
        self.move_button.clicked.connect(lambda: self._start_batch_processing('move'))
        self.rename_button.clicked.connect(lambda: self._start_batch_processing('rename'))
        self.delete_button.clicked.connect(lambda: self._start_batch_processing('delete'))

    def _create_analysis_tab(self, parent):
        """创建统计分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 统计信息显示
        stats_group = QGroupBox("文件统计信息")
        stats_layout = QVBoxLayout()
        self.stats_text = QTextEdit()
        self.stats_text.setFont(QFont("Courier", 10))
        stats_layout.addWidget(self.stats_text)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # 文件类型分布
        type_group = QGroupBox("文件类型分布")
        type_layout = QVBoxLayout()
        self.type_table = QTableWidget()
        self.type_table.setColumnCount(3)
        self.type_table.setHorizontalHeaderLabels(["文件类型", "数量", "总大小"])
        self.type_table.horizontalHeader().setStretchLastSection(True)
        type_layout.addWidget(self.type_table)
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)

        widget.setLayout(layout)
        parent.addTab(widget, "统计分析")

    def _browse_directory(self):
        """浏览目录"""
        directory = QFileDialog.getExistingDirectory(self, "选择目录")
        if directory:
            self.dir_path_edit.setText(directory)

    def _start_directory_scan(self):
        """开始目录扫描"""
        directory = self.dir_path_edit.text()
        if not directory or not os.path.exists(directory):
            self._add_log("请选择有效的目录", "scan")
            return

        # 获取文件类型
        patterns = []
        if self.txt_checkbox.isChecked():
            patterns.append('*.txt')
        if self.py_checkbox.isChecked():
            patterns.append('*.py')
        if self.md_checkbox.isChecked():
            patterns.append('*.md')

        if not patterns:
            self._add_log("请至少选择一种文件类型", "scan")
            return

        # 停止之前的扫描
        if self.current_thread and self.current_thread.isRunning():
            self.current_worker.stop()
            self.current_thread.quit()
            self.current_thread.wait()

        # 创建新的Worker和Thread
        self.current_worker = FileProcessorWorker(directory, patterns)
        self.current_thread = QThread()

        # 移动Worker到新线程
        self.current_worker.moveToThread(self.current_thread)

        # 连接信号
        self.current_worker.status_update.connect(
            lambda msg: self._add_log(msg, "scan")
        )
        self.current_worker.progress.connect(self._on_scan_progress)
        self.current_worker.file_processed.connect(self._on_file_processed)
        self.current_worker.finished.connect(self._on_scan_finished)
        self.current_worker.error.connect(self._on_scan_error)

        self.current_thread.started.connect(self.current_worker.start_processing)

        # 启动线程
        self.current_thread.start()
        self.scan_button.setText("停止扫描")
        self.scan_button.clicked.disconnect()
        self.scan_button.clicked.connect(self._stop_directory_scan)

    def _stop_directory_scan(self):
        """停止目录扫描"""
        if self.current_worker:
            self.current_worker.stop()
        self.scan_button.setText("开始扫描")
        self.scan_button.clicked.disconnect()
        self.scan_button.clicked.connect(self._start_directory_scan)

    def _on_scan_progress(self, current, total):
        """扫描进度更新"""
        self.progress_bar.setValue(int((current / total) * 100))
        self.status_label.setText(f"扫描进度: {current}/{total}")

    def _on_file_processed(self, file_path: str, result: dict):
        """文件处理完成"""
        # 添加到文件树
        file_item = QTreeWidgetItem(self.file_tree)
        file_item.setText(0, result['name'])
        file_item.setText(1, self._format_size(result['size']))
        file_item.setText(2, result['file_type'])
        file_item.setText(3, time.strftime("%Y-%m-%d %H:%M:%S",
                                           time.localtime(result['modified_time'])))
        file_item.setData(0, Qt.UserRole, result)

    def _on_scan_finished(self, results: list):
        """扫描完成"""
        self.scan_button.setText("开始扫描")
        self.scan_button.clicked.disconnect()
        self.scan_button.clicked.connect(self._start_directory_scan)

        self._add_log(f"扫描完成！共处理 {len(results)} 个文件", "scan")
        self._update_analysis_tab(results)
        self.selected_files_label.setText(f"{len(results)} 个文件")

    def _on_scan_error(self, file_path: str, error_msg: str):
        """扫描错误"""
        self._add_log(f"错误处理文件 {file_path}: {error_msg}", "scan")

    def _on_file_selected(self, item: QTreeWidgetItem, column: int):
        """文件选择事件"""
        result = item.data(0, Qt.UserRole)
        if result:
            preview = result.get('content_preview', '')
            if preview:
                self._add_log(f"文件预览 - {result['name']}:\n{preview[:100]}...", "scan")

    def _start_batch_processing(self, operation_type: str):
        """开始批量处理"""
        if self.file_tree.topLevelItemCount() == 0:
            self._add_log("请先扫描文件", "batch")
            return

        # 获取选中的文件
        selected_files = []
        for i in range(self.file_tree.topLevelItemCount()):
            item = self.file_tree.topLevelItem(i)
            result = item.data(0, Qt.UserRole)
            if result:
                selected_files.append(result['path'])

        if not selected_files:
            self._add_log("没有找到要处理的文件", "batch")
            return

        self._add_log(f"开始批量{operation_type}操作，共 {len(selected_files)} 个文件", "batch")

        # 创建批量处理Worker
        batch_worker = BatchFileWorker(selected_files, operation_type)
        batch_thread = QThread()

        batch_worker.moveToThread(batch_thread)

        # 连接信号
        batch_worker.progress.connect(self._on_batch_progress)
        batch_worker.batch_finished.connect(
            lambda results: self._on_batch_finished(results, operation_type)
        )
        batch_worker.error.connect(self._on_batch_error)

        batch_thread.started.connect(batch_worker.process_batch)
        batch_thread.start()

    def _on_batch_progress(self, current, total):
        """批量处理进度"""
        self.progress_bar.setValue(int((current / total) * 100))
        self.status_label.setText(f"批量处理: {current}/{total}")

    def _on_batch_finished(self, results: list, operation_type: str):
        """批量处理完成"""
        success_count = len([r for r in results if r['status'] == 'success'])
        self._add_log(f"批量{operation_type}完成！成功: {success_count}/{len(results)}", "batch")

    def _on_batch_error(self, error_msg: str):
        """批量处理错误"""
        self._add_log(error_msg, "batch")

    def _update_analysis_tab(self, results: list):
        """更新分析选项卡"""
        if not results:
            return

        # 计算统计信息
        total_size = sum(r['size'] for r in results)
        total_lines = sum(r.get('lines', 0) for r in results)
        total_words = sum(r.get('words', 0) for r in results)

        stats_text = "文件处理统计报告\n"
        stats_text += "=" * 50 + "\n"
        stats_text += f"总文件数: {len(results)}\n"
        stats_text += f"总大小: {self._format_size(total_size)}\n"
        stats_text += f"总行数: {total_lines:,}\n"
        stats_text += f"总词数: {total_words:,}\n"
        stats_text += f"平均文件大小: {self._format_size(total_size // len(results))}\n"
        stats_text += "\n"

        # 按文件类型分组
        type_stats = {}
        for result in results:
            file_type = result['file_type']
            if file_type not in type_stats:
                type_stats[file_type] = {'count': 0, 'size': 0}
            type_stats[file_type]['count'] += 1
            type_stats[file_type]['size'] += result['size']

        stats_text += "文件类型分布:\n"
        stats_text += "-" * 30 + "\n"
        for file_type, stats in type_stats.items():
            stats_text += f"{file_type or '无扩展名'}: {stats['count']} 个文件, "
            stats_text += f"{self._format_size(stats['size'])}\n"

        self.stats_text.setText(stats_text)

        # 更新文件类型表格
        self.type_table.setRowCount(len(type_stats))
        for row, (file_type, stats) in enumerate(type_stats.items()):
            self.type_table.setItem(row, 0, QTableWidgetItem(file_type or "无扩展名"))
            self.type_table.setItem(row, 1, QTableWidgetItem(str(stats['count'])))
            self.type_table.setItem(row, 2, QTableWidgetItem(self._format_size(stats['size'])))

    def _update_statistics(self):
        """定期更新统计信息"""
        pass  # 可在此添加定期统计更新逻辑

    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"

    def _add_log(self, message: str, log_type: str = "scan"):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"

        if log_type == "scan":
            self.scan_log.append(log_message)
            # 自动滚动到底部
            scrollbar = self.scan_log.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
        elif log_type == "batch":
            self.batch_log.append(log_message)
            scrollbar = self.batch_log.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭时的清理"""
        if self.current_thread and self.current_thread.isRunning():
            if self.current_worker:
                self.current_worker.stop()
            self.current_thread.quit()
            self.current_thread.wait()
        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = FileProcessingWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()