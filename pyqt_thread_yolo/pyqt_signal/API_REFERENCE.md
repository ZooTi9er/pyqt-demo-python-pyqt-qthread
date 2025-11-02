# 📖 PyQt 多线程 API 参考

<div align="center">

**核心 API 快速参考**

</div>

## 🔧 核心 API

### QObject 类
```python
from PyQt5.QtCore import QObject

# 移动对象到线程
worker.moveToThread(thread)

# 延迟删除对象
worker.deleteLater()

# 获取对象所在线程
current_thread = worker.thread()
```

### QThread 类
```python
from PyQt5.QtCore import QThread

# 创建线程
thread = QThread()

# 启动/停止线程
thread.start()
thread.quit()
thread.wait()

# 检查线程状态
thread.isRunning()

# 获取当前线程
current = QThread.currentThread()
```

### pyqtSignal 函数
```python
from PyQt5.QtCore import pyqtSignal

# 创建信号
progress_signal = pyqtSignal(int)        # 单参数
finished_signal = pyqtSignal(str)       # 字符串参数
data_signal = pyqtSignal(object)       # 对象参数

# 发射信号
progress_signal.emit(50)
finished_signal.emit("完成")
```

## 🔗 信号槽机制

### 连接信号槽
```python
# 基本连接
button.clicked.connect(self.on_button_clicked)

# 指定连接类型
button.clicked.connect(self.on_button_clicked, Qt.QueuedConnection)

# 唯一连接（防止重复）
button.clicked.connect(self.on_button_clicked, Qt.UniqueConnection)

# Lambda 表达式
button.clicked.connect(lambda: print("点击"))

# 断开连接
button.clicked.disconnect(self.on_button_clicked)
```

### 连接类型
- **AutoConnection**: 自动选择连接类型（默认）
- **DirectConnection**: 直接调用（同线程）
- **QueuedConnection**: 队列调用（跨线程）

## 🧵 多线程模式

### moveToThread 模式（推荐）
```python
class Worker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)

    def do_work(self):
        for i in range(101):
            self.progress.emit(i)
            QThread.msleep(50)
        self.finished.emit("完成")

# 使用方式
worker = Worker()
thread = QThread()
worker.moveToThread(thread)

# 连接信号
thread.started.connect(worker.do_work)
worker.progress.connect(self.update_progress)
worker.finished.connect(self.on_finished)

# 启动线程
thread.start()
```

### 继承 QThread 模式
```python
class WorkerThread(QThread):
    progress = pyqtSignal(int)

    def run(self):
        for i in range(101):
            self.progress.emit(i)
            self.msleep(50)

# 使用方式
thread = WorkerThread()
thread.progress.connect(self.update_progress)
thread.start()
```

## 🎨 常用组件

### 进度条
```python
from PyQt5.QtWidgets import QProgressBar

progress_bar = QProgressBar()
progress_bar.setRange(0, 100)
progress_bar.setValue(0)
progress_bar.setFormat("完成度: %p%")
```

### 按钮
```python
from PyQt5.QtWidgets import QPushButton

button = QPushButton("开始任务")
button.clicked.connect(self.start_work)
```

### 标签
```python
from PyQt5.QtWidgets import QLabel

label = QLabel("状态: 等待中")
label.setText("任务进行中...")
```

## 💡 核心代码模板

### moveToThread 完整模板
```python
import sys
from PyQt5.QtCore import QObject, pyqtSignal, QThread
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel

class Worker(QObject):
    # 信号定义
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._should_stop = False

    def do_work(self):
        for i in range(101):
            if self._should_stop:
                break
            self.progress.emit(i)
            QThread.msleep(50)
        self.finished.emit("任务完成")

    def stop(self):
        self._should_stop = True

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_thread()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.button = QPushButton("开始任务")
        self.label = QLabel("等待开始...")
        layout.addWidget(self.button)
        layout.addWidget(self.label)
        self.setLayout(layout)

    def setup_thread(self):
        self.thread = QThread()
        self.worker = Worker()
        self.worker.moveToThread(self.thread)

        self.button.clicked.connect(self.start_work)
        self.thread.started.connect(self.worker.do_work)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.on_finished)
        self.thread.finished.connect(self.worker.deleteLater)

    def start_work(self):
        self.button.setEnabled(False)
        self.thread.start()

    def update_progress(self, value):
        self.label.setText(f"进度: {value}%")

    def on_finished(self, message):
        self.label.setText(message)
        self.button.setEnabled(True)
        self.thread.quit()
        self.thread.wait()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
```

## ✅ 多线程黄金法则

1. **绝不**在工作线程中直接操作GUI组件
2. **永远**使用信号槽进行线程间通信
3. **最佳实践**：使用 moveToThread 模式
4. **优雅停止**：使用 requestInterruption() 而不是 terminate()
5. **资源清理**：在线程退出时清理资源

## 📖 更多资源

- **完整教程**：`pyqt_signal_guide_optimized copy.md`
- **快速参考**：`QUICK_START.md`
- **常见问题**：`FAQ.md`

---

<div align="center">

**🚀 快速开始你的多线程项目！**

</div>