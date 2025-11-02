# 使用 PyQt 的 QThread 防止 GUI 冻结

> 作者：Leodanis Pozo Ramos
> 预计阅读时间：33分钟
> 难度等级：中级
> 主题：GUI编程

PyQt 图形用户界面（GUI）应用程序有一个运行事件循环和 GUI 的**主线程**。如果你在这个**线程**中启动一个**长时间运行的任务**，那么你的 GUI 将会冻结，直到任务终止。在此期间，用户将无法与应用程序交互，导致糟糕的用户体验。幸运的是，PyQt 的**`QThread`** 类允许你解决这个问题。

**在本教程中，你将学习如何：**

*   使用 PyQt 的**`QThread`** 防止 GUI 冻结
*   使用 `QThreadPool` 和 `QRunnable` 创建**可重用的线程**
*   使用信号和槽管理**线程间通信**
*   使用 PyQt 的锁安全地使用**共享资源**
*   开发具有 PyQt 线程支持的 GUI 应用程序的**最佳实践**

为了更好地理解如何使用 PyQt 的线程，最好有一些 [PyQt GUI 编程](https://realpython.com/python-pyqt-gui-calculator/) 和 [Python 多线程编程](https://realpython.com/intro-to-python-threading/) 的先验知识。

## 使用长时间运行任务冻结 GUI

长时间运行任务占用 GUI 应用程序的主线程并导致应用程序冻结是 GUI 编程中的常见问题，几乎总是导致糟糕的用户体验。例如，考虑以下 GUI 应用程序：

![PyQt 冻结 GUI 示例](https://files.realpython.com/media/pyqt-freezing-gui.1a899db536e8.png)

假设你需要**计数**标签来反映**点击我！**按钮的总点击次数。点击**长时间运行任务！**按钮将启动一个需要很长时间才能完成的任务。你的长时间运行任务可能是文件下载、对大型数据库的查询或任何其他资源密集型操作。

以下是使用 PyQt 和单线程执行来编码此应用程序的第一种方法：

```python
import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout, QWidget
)
from PyQt5.QtCore import Qt

class FreezeWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("冻结 GUI 示例")
        self.setGeometry(100, 100, 300, 200)

        # 初始化变量
        self.click_count = 0

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 计数标签
        self.counter_label = QLabel("计数: 0")
        self.counter_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.counter_label)

        # 点击按钮
        self.click_button = QPushButton("点击我！")
        self.click_button.clicked.connect(self.count_clicks)
        layout.addWidget(self.click_button)

        # 长时间任务按钮
        self.long_task_button = QPushButton("长时间运行任务！")
        self.long_task_button.clicked.connect(self.run_long_task)
        layout.addWidget(self.long_task_button)

        # 状态标签
        self.status_label = QLabel("状态: 就绪")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

    def count_clicks(self):
        """计算点击次数"""
        self.click_count += 1
        self.counter_label.setText(f"计数: {self.click_count}")

    def run_long_task(self):
        """运行长时间任务"""
        self.status_label.setText("状态: 正在运行长时间任务...")

        # 模拟一个需要5秒的任务
        for i in range(5):
            time.sleep(1)  # 这会冻结整个 GUI
            self.status_label.setText(f"状态: 任务进行中... {i+1}/5")

        self.status_label.setText("状态: 任务完成！")

app = QApplication(sys.argv)
window = FreezeWindow()
window.show()
sys.exit(app.exec_())
```

在这个冻结 GUI 应用程序中，`.setupUi()` 创建了 GUI 所需的所有图形组件。点击**点击我！**按钮调用 `.countClicks()`，使**计数**标签的文本反映按钮点击次数。

点击**长时间运行任务！**按钮调用 `.runLongTask()`，执行一个需要 `5` 秒才能完成的任务。这是一个使用 [`time.sleep(secs)`](https://realpython.com/python-sleep/) 编码的假设任务，它会暂停调用线程的执行给定的秒数，`secs`。

在 `.runLongTask()` 中，你还调用 `.reportProgress()` 来使**长时间运行步骤**标签反映操作进度。

这个应用程序按你的意图工作吗？运行应用程序并检查其行为：

![PyQt 冻结 GUI 示例](https://files.realpython.com/media/pyqt-freezing-gui-animation.03895ab5576e.gif)

当你点击**点击我！**按钮时，标签显示点击次数。但是，如果你点击**长时间运行任务！**按钮，应用程序会变得冻结和无响应。按钮不再响应点击，标签也不反映应用程序的状态。

五秒后，应用程序的 GUI 再次更新。**计数**标签显示十次点击，反映了 GUI 冻结时发生的五次点击。**长时间运行步骤**标签不反映长时间运行操作的进度。它从零跳到五，没有显示中间步骤。

应用程序的 GUI 冻结是由于主线程被阻塞。主线程忙于处理长时间运行的任务，不会立即响应用户的操作。这是一个烦人的行为，因为用户不确定应用程序是否正确工作或已崩溃。

幸运的是，有一些技术可以用来解决这个问题。一个常用的解决方案是使用**工作线程**在应用程序的主线程之外运行长时间运行的任务。

在下面的部分中，你将学习如何使用 PyQt 的内置线程支持来解决无响应或冻结 GUI 的问题，并在应用程序中提供最佳可能的用户体验。

## 多线程：基础知识

有时你可以将你的程序分成几个较小的**子程序**或**任务**，你可以在几个线程中运行这些任务。这可能会使你的程序更快，或者可能通过在执行长时间任务时防止程序冻结来帮助你改善用户体验。

**线程**是独立的执行流。在大多数操作系统中，线程是[进程](https://en.wikipedia.org/wiki/Process_\(computing\))的组件，进程可以有多个线程[并发](https://en.wikipedia.org/wiki/Concurrent_computing)执行。每个进程代表在给定计算机系统中当前运行的程序或应用程序的实例。

你可以根据需要拥有任意数量的线程。挑战在于确定要使用的正确线程数量。如果你正在处理 [I/O 密集型](https://en.wikipedia.org/wiki/I/O_bound)线程，那么线程数量将受到你可用系统资源的限制。另一方面，如果你正在处理 [CPU 密集型](https://en.wikipedia.org/wiki/CPU-bound)线程，那么你将从数量等于或小于系统中 CPU 核心数量的线程中受益。

构建能够使用不同线程运行多个任务的程序是一种称为**多线程编程**的编程技术。理想情况下，使用这种技术，多个任务独立地同时运行。然而，这并不总是可能的。至少有两个元素可以阻止程序并行运行多个线程：

1.  中央处理器（[CPU](https://en.wikipedia.org/wiki/Central_processing_unit)）
2.  编程语言

例如，如果你有[单核 CPU](https://en.wikipedia.org/wiki/Single-core)机器，那么你不能同时运行多个线程。但是，一些单核 CPU 可以通过允许操作系统在多个线程之间[调度](https://en.wikipedia.org/wiki/Scheduling_\(computing\))处理时间来模拟并行线程执行。这使得你的线程看起来是并行运行的，即使它们实际上是一次运行一个。

另一方面，如果你有[多核 CPU](https://en.wikipedia.org/wiki/Multi-core_processor)机器或[计算机集群](https://en.wikipedia.org/wiki/Computer_cluster)，那么你可能能够同时运行多个线程。在这种情况下，你的编程语言成为一个重要因素。

一些编程语言有内部组件实际上禁止多个线程的真实并行执行。在这些情况下，线程只是看起来并行运行，因为它们利用了任务调度系统。

多线程程序通常比[单线程](https://en.wikipedia.org/wiki/Thread_\(computing\)#Single_threading)程序更难编写、维护和调试，这涉及到在线程间共享资源、[同步](https://en.wikipedia.org/wiki/Synchronization_\(computer_science\))数据访问和协调线程执行的复杂性。这可能导致几个问题：

*   [竞态条件](https://en.wikipedia.org/wiki/Race_condition)是当应用程序的行为由于事件的不可预测顺序而变得不确定时。它通常是由于两个或多个线程在没有适当同步的情况下访问共享资源而导致的。例如，如果读取和写入操作以错误的顺序执行，从不同线程读取和写入内存可能会导致竞态条件。

*   [死锁](https://en.wikipedia.org/wiki/Deadlock)发生在线程无限期等待被锁定的资源被释放时。例如，如果一个线程锁定资源并在使用后不解锁，那么其他线程将无法使用该资源并将无限期等待。如果线程 A 等待线程 B 解锁资源，而线程 B 等待线程 A 解锁不同的资源，也会发生死锁。两个线程最终将永远等待。

*   [活锁](https://en.wikipedia.org/wiki/Deadlock#Livelock)是两个或多个线程重复响应彼此动作的情况。活锁线程无法在特定任务上取得进一步进展，因为它们太忙于响应彼此。但是，它们没有被阻塞或死亡。

*   [饥饿](https://en.wikipedia.org/wiki/Starvation_\(computer_science\))发生在进程从未获得完成工作所需的资源访问权限时。例如，如果你有一个无法获得 CPU 时间访问的进程，那么该进程正在遭受 CPU 时间饥饿，无法完成其工作。

当构建多线程应用程序时，你需要小心保护你的资源和数据免受并发写入或状态修改访问。换句话说，你需要防止多个线程同时访问给定的资源。

各种各样的应用程序可以通过多线程编程在至少三个方面受益：

1.  通过利用多核处理器使你的应用程序更快
2.  通过将其划分为较小的子任务来简化应用程序结构
3.  通过将长时间运行的任务卸载到工作线程来保持你的应用程序响应性和最新状态

在 [Python 的 C 实现](https://docs.python.org/3/reference/introduction.html#alternate-implementations)中，也称为 **CPython**，线程不能并行运行。CPython 有一个[全局解释器锁（GIL）](https://realpython.com/python-gil/)，它基本上是一个锁，只允许一个 Python 线程在给定时间运行。

由于[上下文切换](https://en.wikipedia.org/wiki/Context_switch)在线程之间的开销，这可能会对线程 Python 应用程序的性能产生负面影响。然而，Python 中的多线程可以帮助你在处理长时间运行的任务时解决冻结或无响应应用程序的问题。

## 使用 `QThread` 进行 PyQt 多线程

[Qt](https://doc.qt.io/)，因此 [PyQt](https://www.riverbankcomputing.com/static/Docs/PyQt5/)，提供了自己的基础设施来使用 [`QThread`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#)创建多线程应用程序。PyQt 应用程序可以有两种不同类型的线程：

1.  主线程
2.  工作线程

应用程序的主线程总是存在。这是应用程序及其 GUI 运行的地方。另一方面，**工作线程**的存在取决于应用程序的处理需求。例如，如果你的应用程序通常运行需要很长时间才能完成的繁重任务，那么你可能需要工作线程来运行这些任务并避免应用程序的 GUI 冻结。

### 主线程

在 PyQt 应用程序中，主执行线程也被称为 **GUI 线程**，因为它处理所有小部件和其他 GUI 组件。当你运行应用程序时，Python 启动这个线程。在 `QApplication` 对象上调用 `.exec()` 后，应用程序的[事件循环](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qcoreapplication.html#the-event-loop-and-event-handling)在这个线程中运行。这个线程处理你的窗口、对话框，以及与主机操作系统的通信。

默认情况下，在应用程序主线程中发生的任何事件或任务，包括 GUI 本身上的用户事件，都将**同步**运行，或者一个接一个地运行。所以，如果你在主线程中启动长时间运行的任务，那么应用程序需要等待该任务完成，GUI 变得无响应。

重要的是要注意，你必须在 GUI 线程中创建和更新所有小部件。但是，你可以在工作线程中执行其他长时间运行的任务，并使用它们的结果来提供应用程序的 GUI 组件。这意味着 GUI 组件将作为消费者，由执行实际工作的线程提供信息。

### 工作线程

你可以在 PyQt 应用程序中根据需要创建任意数量的工作线程。工作线程是辅助执行线程，你可以用来将长时间运行的任务从主线程卸载并防止 GUI 冻结。

你可以使用 `QThread` 创建工作线程。每个工作线程可以有自己的事件循环，并支持 PyQt 的[信号和槽机制](https://www.riverbankcomputing.com/static/Docs/PyQt5/signals_slots.html)与主线程通信。如果你在特定线程中创建任何继承自 [`QObject`](https://doc.qt.io/qt-5/qobject.html)的类的对象，那么该对象被认为**属于**或具有对该线程的**亲和性**。它的子对象也必须属于同一线程。

`QThread` 本身不是线程。它是操作系统线程的包装器。真正的线程对象是在你调用 [`QThread.start()`](https://doc.qt.io/qt-5/qthread.html#start)时创建的。

`QThread` 提供了一个高级应用程序编程接口（[API](https://realpython.com/python-api/)）来管理线程。这个 API 包括信号，如 [`.started()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#started) 和 [`.finished()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#finished)，当线程启动和完成时发出。它还包括方法和槽，如 [`.start()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#start)、[`.wait()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#wait)、[`.exit()`](https://doc.qt.io/qt-5/qthread.html#exit)、[`.quit()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#quit)、[`.isFinished()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#isFinished) 和 [`.isRunning()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#isRunning)。

与任何其他线程解决方案一样，使用 `QThread` 你必须保护你的数据和资源免受**并发**或同时访问。否则，你将面临很多问题，包括死锁、数据损坏等等。

## 使用 `QThread` vs Python 的 `threading`

当谈到[在 Python 中使用线程](https://realpython.com/intro-to-python-threading/)时，你会发现 Python [标准库](https://docs.python.org/3/library/index.html)提供了 [`threading`](https://docs.python.org/3/library/threading.html#module-threading)模块的持续和健壮的解决方案。这个模块为在 Python 中进行多线程编程提供了高级 API。

通常，你会在 Python 应用程序中使用 `threading`。但是，如果你使用 PyQt 来构建 GUI 应用程序和 Python，那么你有另一个选择。PyQt 提供了一个完整的、完全集成的、高级 API 来进行多线程。

你可能想知道，在我的 PyQt 应用程序中我应该使用什么，Python 的线程支持还是 PyQt 的线程支持？答案是这取决于情况。

例如，如果你正在构建一个也将有[网络版本](https://realpython.com/python-web-applications/)的 GUI 应用程序，那么 Python 的线程可能更有意义，因为你的后端根本不依赖 PyQt。但是，如果你正在构建裸 PyQt 应用程序，那么 PyQt 的线程适合你。

使用 PyQt 的线程支持提供以下好处：

*   **线程相关类**完全与 PyQt 基础设施的其余部分集成
*   **工作线程**可以有自己的事件循环，这允许事件处理
*   **线程间通信**可以使用信号和槽进行

一个经验法则是，如果你要与库的其余部分交互，就使用 PyQt 的线程支持，否则使用 Python 的线程支持。

## 使用 `QThread` 防止 GUI 冻结

GUI 应用程序中线程的一个常见用途是将长时间运行的任务卸载到工作线程，以便 GUI 保持响应用户的交互。在 PyQt 中，你使用 [`QThread`](https://doc.qt.io/qt-5/qthread.html) 来创建和管理工作线程。

根据 Qt 的文档，有两种[主要方法](https://doc.qt.io/qt-5/qthread.html#details)可以用 `QThread` 创建工作线程：

1.  直接实例化 `QThread` 并创建一个工作 `QObject`，然后调用 [`.moveToThread()`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qobject.html#moveToThread) 在工作器上，使用线程作为参数。工作器必须包含执行特定任务所需的所有功能。
2.  子类化 `QThread` 并重新实现 `.run()`。`.run()` 的实现必须包含执行特定任务所需的所有功能。

实例化 `QThread` 提供并行事件循环。事件循环允许线程拥有的对象在其槽上接收信号，这些槽将在该线程内执行。

另一方面，子类化 `QThread` 允许在没有事件循环的情况下运行并行代码。使用这种方法，你总是可以通过显式调用 [exec()](https://doc.qt.io/qt-5/qthread.html#exec) 创建事件循环。

在本教程中，你将使用第一种方法，这需要以下步骤：

1.  通过子类化 `QObject` 准备一个工作器对象，并将你的长时间运行任务放入其中。
2.  创建工作器类的新实例。
3.  创建一个新的 `QThread` 实例。
4.  通过调用 `.moveToThread(thread)` 在工作器上使用线程作为参数将工作器对象移动到新创建的线程。
5.  连接所需的信号和槽以保证线程间通信。
6.  在 `QThread` 对象上调用 `.start()`。

你可以使用这些步骤将冻结 GUI 应用程序转换为响应式 GUI 应用程序：

```python
import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel,
                            QVBoxLayout, QWidget)
from PyQt5.QtCore import QThread, pyqtSignal, QObject, Qt

class Worker(QObject):
    """工作器类 - 执行长时间任务"""

    # 定义信号
    finished = pyqtSignal()
    progress = pyqtSignal(int)

    def run_long_task(self):
        """执行长时间任务"""
        for i in range(5):
            time.sleep(1)  # 模拟长时间操作
            self.progress.emit((i + 1) * 20)  # 20%, 40%, 60%, 80%, 100%

        self.finished.emit()

class ResponsiveWindow(QMainWindow):
    """响应式主窗口 - 使用 QThread"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("响应式 GUI 示例")
        self.setGeometry(100, 100, 300, 200)

        # 初始化变量
        self.click_count = 0
        self.thread = None
        self.worker = None

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 计数标签
        self.counter_label = QLabel("计数: 0")
        self.counter_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.counter_label)

        # 点击按钮
        self.click_button = QPushButton("点击我！")
        self.click_button.clicked.connect(self.count_clicks)
        layout.addWidget(self.click_button)

        # 长时间任务按钮
        self.long_task_button = QPushButton("开始长时间任务")
        self.long_task_button.clicked.connect(self.start_long_task)
        layout.addWidget(self.long_task_button)

        # 进度标签
        self.progress_label = QLabel("进度: 0%")
        self.progress_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.progress_label)

    def count_clicks(self):
        """计算点击次数"""
        self.click_count += 1
        self.counter_label.setText(f"计数: {self.click_count}")

    def start_long_task(self):
        """开始长时间任务"""
        # 禁用按钮防止重复点击
        self.long_task_button.setEnabled(False)

        # 创建工作线程和工作器
        self.thread = QThread()
        self.worker = Worker()
        self.worker.moveToThread(self.thread)

        # 连接信号和槽
        self.thread.started.connect(self.worker.run_long_task)
        self.worker.finished.connect(self.on_task_finished)
        self.worker.progress.connect(self.update_progress)

        # 启动线程
        self.thread.start()

    def update_progress(self, value):
        """更新进度显示"""
        self.progress_label.setText(f"进度: {value}%")

    def on_task_finished(self):
        """任务完成处理"""
        # 清理线程
        self.thread.quit()
        self.thread.wait()
        self.thread.deleteLater()
        self.thread = None
        self.worker = None

        # 重新启用按钮
        self.long_task_button.setEnabled(True)
        self.progress_label.setText("任务完成！")

app = QApplication(sys.argv)
window = ResponsiveWindow()
window.show()
sys.exit(app.exec_())
```

首先，你做一些必需的[导入](https://realpython.com/python-import/)。然后你运行之前看到的步骤。

在步骤 1 中，你创建 `Worker`，`QObject` 的子类。在 `Worker` 中，你创建两个信号，`finished` 和 `progress`。注意，你必须将信号创建为[类属性](https://realpython.com/python3-object-oriented-programming/#class-and-instance-attributes)。

你还创建一个名为 `.runLongTask()` 的方法，你将执行长时间任务所需的所有代码放在其中。在这个例子中，你使用迭代 `5` 次的 [`for` 循环](https://realpython.com/python-for-loop/)来模拟长时间运行的任务，每次迭代有一秒的延迟。循环还发出 `progress` 信号，指示操作的进度。最后，`.runLongTask()` 发出 `finished` 信号以指出处理已完成。

在步骤 2 到 4 中，你创建一个 `QThread` 实例，它将为运行此任务提供空间，以及一个 `Worker` 实例。你通过在工作器上调用 `.moveToThread()`，使用 `thread` 作为参数，将你的工作器对象移动到线程。

在步骤 5 中，你连接以下信号和槽：

*   线程的 `started` 信号到工作器的 `.runLongTask()` 槽，以确保当你启动线程时，`.runLongTask()` 将自动调用

*   工作器的 `finished` 信号到线程的 `.quit()` 槽，在工作器完成工作时退出 `thread`

*   两个对象中的 `finished` 信号到 `.deleteLater()` 槽，在工作完成后删除工作器和线程对象

最后，在步骤 6 中，你使用 `.start()` 启动线程。

一旦线程运行，你进行一些重置以使应用程序连贯地运行。你禁用**长时间运行任务！**按钮，以防止用户在任务运行时点击它。你还将线程的 `finished` 信号连接到一个 [`lambda` 函数](https://realpython.com/python-lambda/)，当线程完成时启用**长时间运行任务！**按钮。你的最终连接重置**长时间运行步骤**标签的文本。

如果你运行这个应用程序，那么你将在屏幕上获得以下窗口：

![PyQt 响应式 GUI 示例](https://files.realpython.com/media/pyqt-responsive-gui-example.32bcb8d1d10d.gif)

由于你将长时间运行的任务卸载到工作线程，你的应用程序现在完全响应。就是这样！你已成功使用 PyQt 的 `QThread` 解决了你在前面部分看到的冻结 GUI 问题。

## 重用线程：`QRunnable` 和 `QThreadPool`

如果你的 GUI 应用程序大量依赖多线程，那么你将面临与创建和销毁线程相关的巨大开销。你还必须考虑在给定系统上可以启动多少线程，以使你的应用程序保持高效。幸运的是，PyQt 的线程支持也为你提供了这些问题的解决方案。

每个应用程序都有一个全局**线程池**。你可以通过调用 [`QThreadPool.globalInstance()`](https://doc.qt.io/qt-5/qthreadpool.html#globalInstance) 获得对它的引用。

全局线程池维护和管理建议的线程数量，通常基于当前 CPU 中的核心数量。它还处理应用程序线程中任务的排队和执行。池中的线程是可重用的，这可以防止与创建和销毁线程相关的开销。

要创建任务并在线程池中运行它们，你使用 [`QRunnable`](https://doc.qt.io/qt-5/qrunnable.html)。这个类表示需要运行的任务或一段代码。创建和执行**可运行任务**的过程涉及三个步骤：

1.  子类化 `QRunnable` 并使用你要运行的任务代码重新实现 [`.run()`](https://doc.qt.io/qt-5/qrunnable.html#run)。
2.  实例化 `QRunnable` 的子类以创建可运行任务。
3.  使用可运行任务作为参数调用 [`QThreadPool.start()`](https://doc.qt.io/qt-5/qthreadpool.html#start)。

`.run()` 必须包含手头任务所需的代码。对 `.start()` 的调用在池中可用线程之一中启动你的任务。如果没有可用线程，那么 `.start()` 将任务放入池的运行队列中。当线程变得可用时，`.run()` 内的代码在该线程中执行。

这是一个显示如何在代码中实现此过程的 GUI 应用程序：

```python
import sys
import time
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel,
                            QVBoxLayout, QWidget)
from PyQt5.QtCore import QThreadPool, QRunnable, pyqtSignal, QObject, Qt

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

class RunnableTask(QRunnable):
    """可运行任务类"""

    def __init__(self, task_id):
        super().__init__()
        self.task_id = task_id

    def run(self):
        """执行任务"""
        for i in range(5):
            time.sleep(1)
            logging.info(f"任务 {self.task_id} - 步骤 {i+1}/5")

class ThreadPoolWindow(QMainWindow):
    """线程池示例窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("QThreadPool 示例")
        self.setGeometry(100, 100, 400, 200)

        # 获取全局线程池
        self.thread_pool = QThreadPool.globalInstance()

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 信息标签
        info_label = QLabel(f"可用线程数: {self.thread_pool.maxThreadCount()}")
        layout.addWidget(info_label)

        # 启动按钮
        start_button = QPushButton("启动多个任务")
        start_button.clicked.connect(self.start_tasks)
        layout.addWidget(start_button)

        # 状态标签
        self.status_label = QLabel("状态: 就绪")
        layout.addWidget(self.status_label)

    def start_tasks(self):
        """启动多个任务"""
        max_threads = self.thread_pool.maxThreadCount()
        self.status_label.setText(f"状态: 启动 {max_threads} 个任务...")

        # 创建并启动任务
        for i in range(max_threads):
            task = RunnableTask(i + 1)
            self.thread_pool.start(task)

app = QApplication(sys.argv)
window = ThreadPoolWindow()
window.show()
sys.exit(app.exec_())
```

这是这个代码的工作方式：

*   **在第 19 到 28 行**，你子类化 `QRunnable` 并用你要执行的代码重新实现 `.run()`。在这种情况下，你使用通常的循环来模拟长时间运行的任务。对 [`logging.info()`](https://realpython.com/python-logging/) 的调用通过向你的[终端](https://realpython.com/terminal-commands/)屏幕打印消息来通知你操作进度。
*   **在第 52 行**，你获得可用线程的数量。这个数量将取决于你的特定硬件，通常基于你的 CPU 核心。
*   **在第 54 行**，你更新标签的文本以反映你可以运行的线程数。
*   **在第 56 行**，你启动一个 `for` 循环，遍历可用线程。
*   **在第 58 行**，你实例化 `Runnable`，传递循环变量 `i` 作为参数来标识当前线程。然后你在线程池上调用 `.start()`，使用你的可运行任务作为参数。

重要的是要注意，本教程中的一些示例使用带有[基本配置](https://realpython.com/python-logging/#basic-configurations)的 `logging.info()` 向屏幕打印消息。你需要这样做，因为 [`print()` 不是线程安全函数](https://realpython.com/python-print/#thread-safe-printing)，所以在多线程应用程序中使用它可能会搞乱你的输出。幸运的是，`logging` 中的函数是线程安全的，所以你可以在多线程应用程序中使用它们。

如果你运行这个应用程序，那么你将获得以下行为：

![PyQt QRunnable 示例](https://files.realpython.com/media/pyqt-qrunnable-example.c7cfe134b404.gif)

当你点击**点击我！**按钮时，应用程序启动最多四个线程。在后台终端中，应用程序报告每个线程的进度。如果你关闭应用程序，线程将继续运行，直到它们完成各自的任务。

在 Python 中，没有办法从外部停止 `QRunnable` 对象。要解决这个问题，你可以创建一个全局[布尔变量](https://realpython.com/python-boolean/)并从你的 `QRunnable` 子类内部系统地检查它，以在你的变量变为 `True` 时终止它们。

使用 `QThreadPool` 和 `QRunnable` 的另一个缺点是 `QRunnable` 不支持信号和槽，因此线程间通信可能具有挑战性。

另一方面，`QThreadPool` 自动管理线程池并处理在这些线程中排队和执行可运行任务。池中的线程是可重用的，这有助于减少应用程序的开销。

## 与工作 QThread 通信

如果你正在使用 PyQt 进行多线程编程，那么你可能需要在你的应用程序主线程和工作线程之间建立**通信**。这允许你获得工作线程的进度反馈并相应地更新 GUI，向线程发送数据，允许用户中断执行等等。

另一方面，你可能还需要在工作线程之间建立通信，如共享数据缓冲区或任何其他类型的资源。在这种情况下，你需要确保你正在适当地保护你的数据和资源免受并发访问。

### 使用信号和槽

[线程安全](https://en.wikipedia.org/wiki/Thread_safety)对象是可以被多个线程并发访问并保证处于有效状态的对象。PyQt 的信号和槽是线程安全的，所以你可以使用它们来建立线程间通信以及在线程间共享数据。

你可以将从一个线程发出的信号连接到同一线程或不同线程中的槽。这意味着你可以在线程中执行代码，作为响应在同一线程或另一个线程中发出的信号。这在线程之间建立了安全的通信桥梁。

信号也可以包含数据，所以如果你发出一个保存数据的信号，那么你将在连接到该信号的所有槽中接收该数据。

在[响应式 GUI](https://realpython.com/python-pyqt-qthread/#using-qthread-to-prevent-freezing-guis)应用程序示例中，你使用信号和槽机制来建立线程间的通信。例如，你将工作器的 `progress` 信号连接到应用程序的 `.reportProgress()` 槽。`progress` 保存一个表示长时间运行任务进度的整数值，`.reportProgress()` 接收该值作为参数，以便它可以更新**长时间运行步骤**标签。

在不同线程中的信号和槽之间建立连接是 PyQt 中线程间通信的基础。此时，你可能想尝试的一个好练习是在响应式 GUI 应用程序中使用 [`QToolBar`](https://doc.qt.io/qt-5/qprogressbar.html) 对象而不是**长时间运行步骤**标签，使用信号和槽显示操作的进度。

### 在线程间共享数据

创建多线程应用程序通常需要多个线程访问相同的数据或资源。如果多个线程并发访问相同的数据或资源，并且其中至少有一个写入或修改此共享资源，那么你可能面临崩溃、内存或数据损坏、死锁或其他问题。

至少有[两种方法](https://en.wikipedia.org/wiki/Thread_safety#implementation_approaches)可以保护你的数据和资源免受并发访问：

1.  **避免共享状态**使用以下技术：

    *   [不可变对象](https://en.wikipedia.org/wiki/Immutable_object)
    *   [线程本地存储](https://en.wikipedia.org/wiki/Thread-local_storage)
    *   [可重入代码](https://en.wikipedia.org/wiki/Reentrant_\(subroutine\))
2.  **同步对共享状态的访问**使用以下技术：

    *   [原子操作](https://en.wikipedia.org/w/index.php?title=Atomicity_\(programming\)&redirect=no)
    *   [互斥](https://en.wikipedia.org/wiki/Mutual_exclusion)

如果你需要共享资源，那么你应该使用第二种方法。**原子操作**在单个执行步骤中执行，所以它们不能被其他线程中断。它们确保在给定时间只有一个线程会修改资源。

**互斥**是多线程编程中的常见模式。使用[锁](https://en.wikipedia.org/wiki/Lock_\(computer_science\))保护数据和资源的访问，锁是一种同步机制，通常只允许一个线程在给定时间访问资源。

例如，如果线程 A 需要更新全局变量，那么它可以获取该变量的锁。这会阻止线程 B 同时访问变量。一旦线程 A 完成更新变量，它释放锁，线程 B 可以访问变量。这是基于**互斥**原则，通过使线程在访问数据和资源时相互等待来强制同步访问。

重要的是要提到使用锁有显著的代价，并且可能会降低应用程序的整体性能。线程同步强制大多数线程等待资源变得可用，所以你将不再利用并行执行。

PyQt 提供了一些方便的类来保护资源和数据免受并发访问：

*   **[`QMutex`](https://doc.qt.io/qt-5/qmutex.html)**是一个锁类，允许你管理互斥。你可以在给定线程中锁定互斥锁以获得对共享资源的独占访问。一旦互斥锁解锁，其他线程可以获得对资源的访问。

*   **[`QReadWriteLock`](https://doc.qt.io/qt-5/qreadwritelock.html)**类似于 `QMutex`，但区分读取和写入访问。使用这种类型的锁，你可以允许多个线程同时拥有对共享资源的只读访问权限。如果线程需要写入资源，那么所有其他线程必须被阻止，直到写入完成。

*   **[`QSemaphore`](https://doc.qt.io/qt-5/qsemaphore.html)**是 `QMutex` 的泛化，保护一定数量的相同资源。如果信号量保护 _n_ 个资源，而你尝试锁定 _n_ + 1 个资源，那么信号量被阻止，防止线程访问资源。

使用 PyQt 的锁类，你可以保护你的数据和资源并防止很多问题。下一节展示了如何使用 `QMutex` 来实现这些目的的示例。

### 使用 `QMutex` 保护共享数据

`QMutex` 通常在多线程 PyQt 应用程序中使用，以防止多个线程并发访问共享数据和资源。在本节中，你将编码一个使用 `QMutex` 对象保护全局变量免受并发写入访问的 GUI 应用程序。

要学习如何使用 `QMutex`，你将编码一个管理银行账户的示例，两个人可以随时从中取款。在这种情况下，你需要保护账户余额免受并行访问。否则，人们最终可能提取超过他们在银行拥有的钱。

例如，假设你有一个 $100 的账户。两个人同时检查可用余额并看到账户有 $100。他们每个人都认为他们可以提取 $60 并在账户中留下 $40，所以他们继续进行交易。账户中的结果余额将是 -$20，这可能是一个重大问题。

要编码示例，你将首先导入所需的模块、函数和类。你还添加基本的 `logging` 配置并定义两个全局变量：

```python
balance = 100  # 银行账户余额
mutex = QMutex()  # 用于保护余额的互斥锁
```

`balance` 是一个全局变量，你将用它来存储银行账户的当前余额。`mutex` 是一个 `QMutex` 对象，你将用它来保护 `balance` 免受并行访问。换句话说，使用 `mutex`，你将防止多个线程同时访问 `balance`。

下一步是创建一个包含管理如何从银行账户取款代码的 `QObject` 子类。你将调用该类 `AccountManager`：

```python
class AccountManager(QObject):
    """账户管理器类"""

    # 定义信号
    finished = pyqtSignal()
    updated_balance = pyqtSignal(int)

    def __init__(self, person_name, withdraw_amount):
        super().__init__()
        self.person_name = person_name
        self.withdraw_amount = withdraw_amount

    def withdraw(self):
        """取款操作"""
        global balance

        # 获取锁
        mutex.lock()

        try:
            current_balance = balance
            logging.info(f"{self.person_name} 检查余额: {current_balance}")

            if current_balance >= self.withdraw_amount:
                time.sleep(0.1)  # 模拟处理时间
                balance -= self.withdraw_amount
                logging.info(f"{self.person_name} 成功取款 {self.withdraw_amount}")
            else:
                logging.info(f"{self.person_name} 取款失败（余额不足）")

            self.updated_balance.emit(balance)

        finally:
            # 释放锁
            mutex.unlock()

        self.finished.emit()
```

在 `AccountManager` 中，你首先定义两个信号：

1.  **`finished`** 指示类何时完成其工作。
2.  **`updated_balance`** 指示 `balance` 何时被更新。

然后你定义 `.withdraw()`。在这个方法中，你执行以下操作：

*   显示一条消息，指出想要取款的人
*   使用 [`global`](https://realpython.com/python-scope-legb-rule/#the-global-statement) 语句从 `.withdraw()` 内使用 `balance`
*   在 `mutex` 上调用 `.lock()` 以获取锁并保护 `balance` 免受并行访问
*   检查账户余额是否允许取款手头的金额
*   调用 `sleep()` 来模拟操作需要一些时间完成
*   将余额减少所需的钱数
*   显示消息以通知交易是否被接受
*   发出 `updated_balance` 信号以通知余额已更新
*   释放锁以允许其他线程访问 `balance`
*   发出 `finished` 信号以通知操作已完成

此应用程序将显示如下窗口：

![账户管理器 GUI](https://files.realpython.com/media/account-manager-gui.b9050a0da8b2.png)

以下是创建此 GUI 的所需代码：

```python
import sys
import time
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel,
                            QVBoxLayout, QWidget)
from PyQt5.QtCore import QThread, QMutex, pyqtSignal, QObject, Qt

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# 全局变量
balance = 100
mutex = QMutex()

class AccountManager(QObject):
    # ... (如上定义) ...

class BankWindow(QMainWindow):
    """银行主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("银行账户管理")
        self.setGeometry(100, 100, 400, 200)

        # 初始化变量
        self.threads = []

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 余额标签
        self.balance_label = QLabel(f"当前余额: {balance}元")
        self.balance_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.balance_label)

        # 取款按钮
        withdraw_button = QPushButton("两人同时取款")
        withdraw_button.clicked.connect(self.start_withdrawal)
        layout.addWidget(withdraw_button)

        # 状态标签
        self.status_label = QLabel("状态: 就绪")
        layout.addWidget(self.status_label)

    def start_withdrawal(self):
        """开始取款操作"""
        self.status_label.setText("状态: 正在处理取款...")

        # 创建两个人同时取款
        persons = [
            ("张三", 60),
            ("李四", 60)
        ]

        for person_name, amount in persons:
            manager = AccountManager(person_name, amount)
            thread = QThread()

            manager.moveToThread(thread)

            # 连接信号和槽
            thread.started.connect(manager.withdraw)
            manager.finished.connect(thread.quit)
            manager.finished.connect(thread.deleteLater)
            manager.updated_balance.connect(self.update_balance)

            self.threads.append(thread)
            thread.start()

    def update_balance(self, new_balance):
        """更新余额显示"""
        self.balance_label.setText(f"当前余额: {new_balance}元")
        global balance
        balance = new_balance

        # 检查是否所有线程都完成了
        active_threads = sum(1 for t in self.threads if t.isRunning())
        if active_threads == 0:
            self.status_label.setText("状态: 取款操作完成")

app = QApplication(sys.argv)
window = BankWindow()
window.show()
sys.exit(app.exec_())
```

如果你从命令行运行这个应用程序，那么你将获得以下行为：

![账户管理器示例](https://files.realpython.com/media/account-manager-example.ed39ea2ca678.gif)

后台终端中的输出显示线程工作。在这个例子中使用 `QMutex` 对象允许你保护银行账户余额并同步对它的访问。这防止用户提取超过可用余额的钱数。

## PyQt 多线程：最佳实践

在 PyQt 中构建多线程应用程序时有一些最佳实践可以应用。这是一个非详尽的列表：

*   避免在 PyQt 应用程序的主线程中启动长时间运行的任务。
*   使用 `QObject.moveToThread()` 和 `QThread` 对象创建工作线程。
*   如果你需要管理工作线程池，请使用 `QThreadPool` 和 `QRunnable`。
*   使用信号和槽建立安全的线程间通信。
*   使用 `QMutex`、`QReadWriteLock` 或 `QSemaphore` 防止线程并发访问共享数据和资源。
*   确保在完成线程之前解锁或释放 `QMutex`、`QReadWriteLock` 或 `QSemaphore`。
*   在有多个 [`return` 语句](https://realpython.com/python-return-statement/)的函数中在所有可能的执行路径中释放锁。
*   不要尝试从工作线程创建、访问或更新 GUI 组件或小部件。
*   不要尝试将具有父子关系的 `QObject` 移动到不同的线程。

如果你在 PyQt 中处理线程时始终应用这些最佳实践，那么你的应用程序将减少错误，更准确和健壮。你将防止数据损坏、死锁、竞态条件等问题。你还将为你的用户提供更好的体验。

## 结论

在 PyQt 应用程序的主线程中执行长时间运行的任务可能导致应用程序的 GUI 冻结并变得无响应。这是 [GUI 编程](https://realpython.com/learning-paths/python-gui-programming/)中的常见问题，可能导致糟糕的用户体验。使用 [PyQt 的 `QThread`](https://www.riverbankcomputing.com/static/Docs/PyQt5/api/qtcore/qthread.html#) 创建工作线程来卸载长时间运行的任务有效地解决了 GUI 应用程序中的这个问题。

**在本教程中，你已经学会了如何：**

*   使用 PyQt 的**`QThread`** 防止 GUI 应用程序冻结
*   使用 PyQt 的 `QThreadPool` 和 `QRunnable` 创建**可重用的 `QThread` 对象**
*   使用信号和槽在 PyQt 中进行**线程间通信**
*   使用 PyQt 的锁类安全地使用**共享资源**

你还学到了一些适用于 PyQt 多线程编程及其内置线程支持的最佳实践。

---

**原文链接**: https://realpython.com/python-pyqt-qthread/
**翻译时间**: 2025-10-28
**翻译者**: Claude AI