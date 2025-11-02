# `qthread_example.py` 说明文档

## 1. 概述

`qthread_example.py` 文件演示了如何在 PyQt5 应用程序中正确使用 `QThread` 和 `QObject` 来执行耗时操作，而不会阻塞主用户界面 (UI) 线程。这种模式对于保持应用程序的响应性至关重要，尤其是在执行诸如数据处理、网络请求或文件 I/O 等长时间运行的任务时。

## 2. 高层架构

以下 Mermaid 图展示了 `qthread_example.py` 中主要组件及其交互的高层架构。

```mermaid
graph TD
    A[QApplication] --> B(MyApp);
    B --> C(QThread);
    B --> D(Worker);
    D -- moveToThread --> C;

    C -- started --> D;
    D -- run --> E(耗时任务);
    E -- finished --> D;
    D -- finished --> C;
    D -- finished --> B;
    C -- finished --> B;
    C -- finished --> C;

    subgraph MyApp
        B
    end

    subgraph QThread
        C
    end

    subgraph Worker
        D
        E
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#cfc,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
```

## 3. 代码解释

### 3.1. `Worker` 类

`Worker` 类继承自 `QObject`，旨在在单独的线程中执行耗时任务。

*   **`finished = pyqtSignal()`**: 一个信号，在 `run` 方法完成其任务后发出。
*   **`__init__(self)`**: 构造函数初始化 `_is_stop_requested` 标志为 `False`。
*   **`@pyqtSlot() request_stop(self)`**: 一个槽，当发出此槽时，将 `_is_stop_requested` 标志设置为 `True`，允许 `run` 方法提前停止执行。
*   **`@pyqtSlot() run(self)`**: 实际的耗时任务。它包含一个循环，模拟长时间运行的操作。它会定期打印进度，并检查 `_is_stop_requested` 标志以响应停止请求。任务完成后，它会发出 `finished` 信号。

### 3.2. `MyApp` 类

`MyApp` 类继承自 `QMainWindow`，是应用程序的主窗口，负责设置和管理工作线程。

*   **`__init__(self, parent=None)`**:
    *   实例化 `Worker` 和 `QThread`。
    *   **`self.worker.moveToThread(self.thread)`**: 关键步骤。它将 `Worker` 对象移动到新创建的 `QThread` 的上下文中。这意味着 `Worker` 的所有槽和信号都将在 `QThread` 所在的线程中执行。
    *   **信号连接**:
        *   `self.thread.started.connect(self.worker.run)`: 当 `QThread` 启动时，`Worker` 的 `run` 方法将被调用。
        *   `self.thread.finished.connect(self.on_thread_finished)`: 当 `QThread` 完成时，调用 `on_thread_finished` 槽。
        *   `self.thread.finished.connect(self.thread.deleteLater)`: 当 `QThread` 完成时，安排 `QThread` 对象进行删除。
        *   `self.worker.finished.connect(self.thread.quit)`: 当 `Worker` 完成其任务时，`QThread` 将退出其事件循环。
        *   `self.worker.finished.connect(self.worker.deleteLater)`: 当 `Worker` 完成时，安排 `Worker` 对象进行删除。
    *   **`self.thread.start()`**: 启动 `QThread`，这将触发 `self.thread.started` 信号，进而调用 `self.worker.run`。
*   **`@pyqtSlot() on_thread_finished(self)`**: 当线程完成时打印一条消息。
*   **`@pyqtSlot() on_worker_finished(self)`**: (此槽在当前代码中未直接使用，但展示了如何响应 `Worker` 的完成信号) 打印一条消息，然后退出并等待线程完成。

### 3.3. 主执行块

*   **`if __name__ == "__main__":`**: 标准 Python 入口点。
    *   `app = QApplication(sys.argv)`: 创建 `QApplication` 实例。
    *   `example = MyApp()`: 创建 `MyApp` 实例，这将启动工作线程。
    *   `sys.exit(app.exec_())`: 启动应用程序的事件循环。

## 4. 结论

此示例提供了一个清晰的模板，用于在 PyQt5 应用程序中实现响应式多线程。通过将耗时任务卸载到单独的 `QThread` 中运行的 `QObject` (`Worker`)，应用程序的 UI 保持响应，从而提供更好的用户体验。信号和槽机制用于安全地跨线程通信和管理对象的生命周期。