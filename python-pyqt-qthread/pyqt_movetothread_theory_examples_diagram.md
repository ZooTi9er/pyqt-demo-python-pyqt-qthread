# PyQt MoveToThread 理论示例类图

这是基于文档中理论示例的完整类图结构，展示了更复杂和可扩展的设计模式。

```mermaid
classDiagram
    class QObject {
        <<base class>>
    }
    
    class QMainWindow {
        <<base class>>
    }
    
    class BaseWorker {
        <<Abstract Worker Base Class>>
        +progress: pyqtSignal(int)
        +status: pyqtSignal(str)
        +finished: pyqtSignal()
        +error: pyqtSignal(str)
        +__init__()
        +start_task()
        +stop_task()
        +run_task()* <<abstract>>
        +emit_progress(current: int, total: int)
        +emit_status(message: str)
        +cleanup()
    }
    
    class ThreadedWindow {
        <<Thread Management Base Class>>
        +__init__()
        +start_worker_task(worker_class, *args, **kwargs)
        +connect_worker_signals(worker, thread)
        +on_worker_progress(value: int)
        +on_worker_status(message: str)
        +on_worker_finished(worker, thread)
        +on_worker_error(error_msg: str)
        +cleanup_all_workers()
    }
    
    class FileProcessingWorker {
        <<File Processing Implementation>>
        +__init__(file_list)
        +run_task()
        +process_single_file(file_path)
    }
    
    class MainWindow {
        <<Main Application Window>>
        +__init__()
        +setup_ui()
        +start_processing()
        +stop_processing()
        +on_worker_progress(value: int)
        +on_worker_status(message: str)
        +on_worker_finished(worker, thread)
        +closeEvent(event)
    }
    
    QObject <|-- BaseWorker
    QMainWindow <|-- ThreadedWindow
    BaseWorker <|-- FileProcessingWorker
    ThreadedWindow <|-- MainWindow
    MainWindow --> FileProcessingWorker : creates and manages
    ThreadedWindow --> BaseWorker : manages worker lifecycle
```

## 说明

这个理论示例类图展示了一个更完整和可扩展的 PyQt 多线程架构：

1. **BaseWorker 类**：抽象基类，定义了所有工作线程的通用接口和信号
   - 提供标准的进度、状态、完成和错误信号
   - 包含任务生命周期管理方法
   - 定义抽象的 run_task() 方法供子类实现

2. **ThreadedWindow 类**：线程管理基类，提供工作线程的通用管理功能
   - 封装了工作线程的创建、信号连接和清理逻辑
   - 提供标准的信号处理方法
   - 支持多个工作线程的管理

3. **FileProcessingWorker 类**：具体的工作线程实现
   - 继承 BaseWorker 并实现 run_task() 方法
   - 专门用于文件处理任务

4. **MainWindow 类**：主窗口，继承自 ThreadedWindow
   - 实现具体的用户界面逻辑
   - 重写信号处理方法以更新 UI
   - 管理应用程序的生命周期

这种设计模式提供了更好的代码复用性、可扩展性和维护性，适合复杂的多线程 PyQt 应用程序。