# ⚡ PyQt 多线程快速参考

<div align="center">

**🚀 5分钟体验 + 核心代码模板**

从快速入门到实际应用的完整指南

</div>

## 🎯 5分钟快速体验

### 体验目标
在5分钟内，你将：
- ✅ 创建你的第一个PyQt窗口
- ✅ 理解信号槽的基本概念
- ✅ 体验GUI"冻结"问题
- ✅ 感受多线程的威力
- ✅ 探索企业级应用

### 快速体验步骤

```bash
# 第1步：第一个窗口（1分钟）
python 00_hello_gui.py

# 第2步：信号槽基础（1分钟）
python 01_basic_signal_slot.py

# 第3步：体验GUI冻结（1分钟）
python 02.5_why_multithread.py

# 第4步：多线程解决方案（1分钟）
python 03_multithreaded_signal_slot.py

# 第5步：企业级应用（1分钟）
python 11_multithreaded_gui.py
```

---

## 🛠️ 环境配置

### 快速安装
```bash
# 安装PyQt5
pip install PyQt5

# 验证安装
python -c "from PyQt5.QtWidgets import QApplication; print('PyQt5安装成功')"
```

### 系统要求
- Python 3.7+
- PyQt5 5.15.0+

---

## 💡 核心代码模板

### moveToThread模式（推荐）
```python
import sys
from PyQt5.QtCore import QObject, pyqtSignal, QThread
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton

class Worker(QObject):
    # 定义信号
    progress_updated = pyqtSignal(int)
    task_finished = pyqtSignal(str)

    def run_task(self):
        # 耗时任务代码
        for i in range(101):
            self.progress_updated.emit(i)
            # 模拟耗时操作
            import time
            time.sleep(0.01)
        self.task_finished.emit("任务完成！")

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_thread()
        self.setup_ui()

    def setup_ui(self):
        self.button = QPushButton("开始任务")
        self.button.clicked.connect(self.start_task)

        layout = QVBoxLayout()
        layout.addWidget(self.button)
        self.setLayout(layout)

    def setup_thread(self):
        # 创建工作线程
        self.thread = QThread()
        self.worker = Worker()

        # 将worker移动到线程
        self.worker.moveToThread(self.thread)

        # 连接信号
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.task_finished.connect(self.task_completed)
        self.thread.started.connect(self.worker.run_task)
        self.worker.task_finished.connect(self.thread.quit)

        # 启动线程
        self.thread.start()

    def start_task(self):
        self.button.setEnabled(False)

    def update_progress(self, value):
        print(f"进度: {value}%")

    def task_completed(self, message):
        print(message)
        self.button.setEnabled(True)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
```

### 继承QThread模式
```python
import sys
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton

class WorkerThread(QThread):
    progress_updated = pyqtSignal(int)

    def run(self):
        for i in range(101):
            self.progress_updated.emit(i)
            import time
            time.sleep(0.01)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.thread = WorkerThread()
        self.thread.progress_updated.connect(self.update_progress)

        button = QPushButton("开始", self)
        button.clicked.connect(self.thread.start)

    def update_progress(self, value):
        print(f"进度: {value}%")
```

---

## 🔧 多线程黄金法则

1. **绝不**在工作线程中直接操作GUI
2. **永远**使用信号槽进行线程间通信
3. **最佳实践**是使用`moveToThread()`模式
4. **优雅退出**使用`requestInterruption()`
5. **记得清理资源**，避免内存泄漏

---

## 🚨 常见问题速查

### Q: 程序运行时出现中文乱码？
A: 确保终端支持UTF-8编码，PyQt5默认支持中文显示。

### Q: 多线程程序没有效果？
A: 检查是否正确使用了 moveToThread 和信号槽机制。

### Q: 企业级应用无法启动？
A: 确保安装了完整的PyQt5组件：`pip install PyQt5`

### Q: 界面仍然冻结？
A: 确保工作对象已经移动到线程：`worker.moveToThread(thread)`

### Q: 如何优雅停止线程？
A: 使用标志位和 `requestInterruption()`，不要使用 `terminate()`

---

## 📈 学习路径建议

### 完全零基础（2-3小时）
```
00_hello_gui.py → 01_basic_signal_slot.py → 02.5_why_multithread.py
→ 03_multithreaded_signal_slot.py → 11_multithreaded_gui.py
```

### 有Python基础（1-2小时）
```
01_basic_signal_slot.py → 03_multithreaded_signal_slot.py
→ 11_multithreaded_gui.py → 完整教程
```

### 急需应用（30-60分钟）
```
快速体验 → 核心模板 → 实际应用
```

---

## 🎯 核心概念速览

### 信号槽机制
```python
# 信号槽就像电灯开关和灯泡
button.clicked.connect(self.on_button_click)  # 连接开关到灯泡
```

### 多线程模式
```python
# moveToThread 模式 - PyQt推荐方式
worker = Worker()
worker.moveToThread(thread)
```

### 线程安全通信
```python
# 跨线程通信必须使用信号槽
progress_updated = pyqtSignal(int)  # 工作线程信号
```

---

## 📖 更多资源

- **🎓 完整教程**：`pyqt_signal_guide_optimized copy.md` - 1210行详细学习教程
- **❓ 常见问题**：`FAQ.md` - 疑难解答
- **🔧 API参考**：`API_REFERENCE.md` - 技术文档

---

<div align="center">

**🎊 开始你的 PyQt 多线程编程之旅！**

快速体验 → 理解概念 → 掌握模板 → 实际应用

**祝你编程愉快！** 🚀

</div>