# PyQt QThread 完整教程

**概述**: 在本教程中，你将学习如何使用 PyQt `QThread` 来创建响应式的 Qt 应用程序。

## PyQt QThread 类简介

如果程序有长时间运行的操作，它可能会在短时间内出现卡顿。在某些情况下，程序会完全冻结。

因此，在开发 PyQt 程序时，你应该知道如何处理这些情况。要做到这一点，你可以利用多线程技术。

如果你不熟悉线程概念，可以在 Python 并发系列中了解更多信息。

Python 有许多用于处理线程的模块，如 threading 和 `concurrent.futures`。

虽然你可以使用这些模块，但 PyQt 通过使用 `QThread` 类和其他类提供了更好的方式。

### 主线程和工作线程

Qt 应用程序是基于事件的。当你调用 `exec()` 方法时，它会启动一个事件循环并创建一个被称为**主线程**的线程。

**PyQt 事件循环示意图**：

```
┌─────────────────────────────────┐
│        主线程 (Main Thread)      │
├─────────────────────────────────┤
│  ┌─────────────────────────────┐ │
│  │      事件循环 (Event Loop)   │ │
│  │  ┌─────┐  ┌─────┐  ┌─────┐ │ │
│  │  │事件 │→ │处理 │→ │事件 │ │ │
│  │  │队列 │  │事件 │  │分发 │ │ │
│  │  └─────┘  └─────┘  └─────┘ │ │
│  └─────────────────────────────┘ │
│                                   │
│  GUI 组件更新                      │
│  用户交互处理                      │
└─────────────────────────────────┘
```

*图示说明：PyQt 事件循环 - 主线程中运行的事件循环机制*

在主线程中发生的任何事件都在主事件循环中同步运行。

为了利用多线程的优势，你需要创建一个**次级线程**来将长时间运行的操作从主线程中卸载。这些次级线程通常被称为**工作线程**。

要在主线程和工作线程之间进行通信，你使用信号和槽机制。使用 `QThread` 类的步骤如下：

首先，创建一个继承自 `QObject` 的类，并将长时间运行的操作卸载到这个类中。

```python
class Worker(QObject):
    pass
```

我们继承 `QObject` 类的原因是想要使用信号和槽机制。

接下来，从主线程创建工作线程和工作对象

```python
self.worker = Worker()
self.worker_thread = QThread()
```

这里的 self 是 `QMainWindow` 或 `QWidget` 的实例。

然后，将 Worker 类的信号和槽与主线程连接。

之后，通过调用工作对象的 `moveToThread()` 方法将工作移动到工作线程：

```python
self.worker.moveToThread(self.worker_thread)
```

最后，启动工作线程：

```python
self.worker_thread.start()
```

需要注意的是，你应该只通过信号和槽与工作线程通信。不要从主线程调用它的任何方法。例如：

```python
self.worker.do_some_work() # 不要这样做
```

注意，使用 `QThread` 类的另一种方式是继承它并重写 `run()` 方法。然而，这不是推荐的方式。请在此处找到详细答案。

## PyQt QThread 示例

我们将创建一个使用 `QThread` 的简单程序：

![PyQt QThread](https://www.pythontutorial.net/wp-content/uploads/2022/10/PyQt-QThread.png)

该程序包含一个进度条和一个按钮。当你点击开始按钮时，长时间运行的操作将在工作线程中运行，并通过信号和槽机制将进度更新回主线程。

以下是完整的程序：

```python
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout, QProgressBar
from PyQt6.QtCore import QThread, QObject, pyqtSignal as Signal, pyqtSlot as Slot
import time

class Worker(QObject):
    progress = Signal(int)
    completed = Signal(int)

    @Slot(int)
    def do_work(self, n):
        for i in range(1, n+1):
            time.sleep(1)
            self.progress.emit(i)

        self.completed.emit(i)

class MainWindow(QMainWindow):
    work_requested = Signal(int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setGeometry(100, 100, 300, 50)
        self.setWindowTitle('QThread Demo')

        # 设置控件
        self.widget = QWidget()
        layout = QVBoxLayout()
        self.widget.setLayout(layout)
        self.setCentralWidget(self.widget)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setValue(0)

        self.btn_start = QPushButton('Start', clicked=self.start)

        layout.addWidget(self.progress_bar)
        layout.addWidget(self.btn_start)

        self.worker = Worker()
        self.worker_thread = QThread()

        self.worker.progress.connect(self.update_progress)
        self.worker.completed.connect(self.complete)

        self.work_requested.connect(self.worker.do_work)

        # 将工作移动到工作线程
        self.worker.moveToThread(self.worker_thread)

        # 启动线程
        self.worker_thread.start()

        # 显示窗口
        self.show()

    def start(self):
        self.btn_start.setEnabled(False)
        n = 5
        self.progress_bar.setMaximum(n)
        self.work_requested.emit(n)

    def update_progress(self, v):
        self.progress_bar.setValue(v)

    def complete(self, v):
        self.progress_bar.setValue(v)
        self.btn_start.setEnabled(True)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())
```

### 工作原理

#### 定义工作类

`Worker` 类继承自 `QObject` 类，以便支持信号和槽。在实践中，你将长时间的操作移动到 Worker 类：

```python
class Worker(QObject):
```

`Worker` 类有两个信号：

*   progress（进度）
*   completed（完成）

这些信号是 `pyqtSignal` 类的实例。因为我们导入 `pyqtSignal` 作为 `Signal`，所以我们可以使用 `Signal` 代替：

```python
progress = Signal(int)
completed = Signal(int)
```

进度和完成信号都接受一个整数参数。

`Worker` 类将在部分工作完成时发出进度信号，在工作完成时发出完成信号。

Worker 类有 `do_work()` 方法：

```python
@Slot(int)
def do_work(self, n):
    for i in range(1, n+1):
        time.sleep(1)
        self.progress.emit(i)

    self.completed.emit(i)
```

`do_work()` 方法有 @Slot() 装饰器（或 `pyqtSlot`）。@Slot() 装饰器将 `do_work()` 方法转换为槽。

@Slot() 装饰器是可选的。但是，将信号连接到装饰的 Python 方法可以帮助减少内存使用并使其稍微快一些。

`do_work()` 方法接受一个整数。它从 1 到参数的范围进行迭代。在每次迭代中，它使用 `time.sleep()` 暂停一秒钟，并使用 `emit()` 方法发出带有当前值的进度信号。

完成后，`do_work()` 方法发出带有最后整数值的完成信号。

#### 主线程和工作线程之间的通信

首先，在 `MainWindow` 类中创建一个信号：

```python
work_requested = Signal(int)
```

其次，创建 `Worker` 对象和工作线程：

```python
self.worker = Worker()
self.worker_thread = QThread()
```

第三，将工作对象的进度和完成信号与主窗口的方法连接：

```python
self.worker.progress.connect(self.update_progress)
self.worker.completed.connect(self.complete)
```

第四，将 `MainWindow` 的 `work_requested` 信号与工作对象的 `do_work` 方法连接：

```python
self.work_requested.connect(self.worker.do_work)
```

第五，通过调用 `moveToThread()` 方法将工作移动到工作线程：

```python
self.worker.moveToThread(self.worker_thread)
```

最后，启动工作线程：

```python
self.worker_thread.start()
```

## 总结

*   使用 `QThread` 类创建工作线程，将长时间操作从主线程卸载。
*   使用信号和槽在主线程和工作线程之间进行通信。

---

**来源**: https://www.pythontutorial.net/pyqt/pyqt-qthread/
**下载日期**: 2025-11-01