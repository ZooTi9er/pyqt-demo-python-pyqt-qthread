# PyQt MoveToThread 实际代码类图

这是基于 2.py 中实际可运行代码的类图结构。

```mermaid
classDiagram
    class QObject {
        <<base class>>
    }
    
    class QMainWindow {
        <<base class>>
    }
    
    class Worker {
        <<PyQt Worker>>
        +finished: pyqtSignal()
        +progress: pyqtSignal(int)
        +runLongTask()
    }
    
    class Window {
        <<PyQt Main Window>>
        -clicksCount: int
        -thread: QThread
        -worker: Worker
        +__init__()
        +setupUi()
        +countClicks()
        +reportProgress(n: int)
        +runLongTask()
    }
    
    QObject <|-- Worker
    QMainWindow <|-- Window
    Window --> Worker : uses
    Window --> QThread : manages
```

## 说明

这个类图展示了实际代码中的核心组件：

1. **Worker 类**：继承自 QObject，包含两个信号（finished 和 progress）和一个执行长时间任务的方法
2. **Window 类**：继承自 QMainWindow，管理用户界面和线程操作
3. **关系**：Window 类使用 Worker 实例来执行后台任务，并通过 QThread 管理线程生命周期

这个结构是 PyQt 中使用 moveToThread() 方法的标准模式，确保 GUI 响应性同时执行后台任务。