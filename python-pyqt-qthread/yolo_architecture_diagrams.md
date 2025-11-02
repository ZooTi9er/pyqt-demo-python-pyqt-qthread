# YOLO 项目架构图 - QThread 使用模式对比

## 1. 整体架构对比

```mermaid
graph TB
    subgraph "YOLO 应用程序"
        A[主GUI线程] --> B{选择线程模式}
        
        B -->|模式1| C[继承QThread模式]
        B -->|模式2| D[QObject+moveToThread模式]
        
        C --> E[YoloWorkerThread]
        D --> F[YoloWorkerObject]
        
        E --> G[视频处理]
        F --> G
        
        G --> H[结果显示]
        H --> A
    end
```

## 2. 模式1: 继承 QThread 架构

```mermaid
sequenceDiagram
    participant Main as 主线程
    participant GUI as GUI主窗口
    participant Worker as YoloWorker(QThread)
    participant Video as 视频源
    
    Main->>GUI: 启动应用
    GUI->>Worker: 创建Worker实例
    GUI->>Worker: 设置视频源
    GUI->>Worker: start()
    
    Note over Worker: 继承QThread，重写run方法
    Worker->>Video: 打开视频源
    loop 处理视频帧
        Worker->>Video: 读取帧
        Worker->>Worker: YOLO检测
        Worker->>GUI: 发送处理结果信号
        GUI->>GUI: 更新显示
    end
    
    GUI->>Worker: stop()
    Worker->>Worker: _running = False
    Worker->>Video: 释放资源
```

## 3. 模式2: QObject + moveToThread 架构

```mermaid
sequenceDiagram
    participant Main as 主线程
    participant GUI as GUI主窗口
    participant Thread as QThread
    participant Worker as YoloWorker(QObject)
    participant Video as 视频源
    
    Main->>GUI: 启动应用
    GUI->>Thread: 创建QThread实例
    GUI->>Worker: 创建Worker实例
    GUI->>Worker: moveToThread(thread)
    
    Note over GUI,Worker: 对象与线程分离
    GUI->>Worker: 设置视频源
    GUI->>Thread: 连接信号槽
    GUI->>Thread: start()
    
    Thread->>Worker: started信号触发run_task
    Worker->>Video: 打开视频源
    loop 处理视频帧
        Worker->>Video: 读取帧
        Worker->>Worker: YOLO检测
        Worker->>GUI: 发送处理结果信号
        GUI->>GUI: 更新显示
    end
    
    GUI->>Worker: stop()
    Worker->>Worker: _running = False
    Worker->>Video: 释放资源
    Worker->>Thread: quit()
    Thread->>Thread: wait()
```

## 4. 类关系图对比

### 模式1: 继承关系

```mermaid
classDiagram
    class QThread {
        +start()
        +stop()
        +wait()
        +run()
    }
    
    class YoloWorkerThread {
        -model_cfg: str
        -model_weights: str
        -classes_file: str
        -net: cv2.dnn_Net
        -video_source: str
        -_running: bool
        +load_model()
        +set_video_source()
        +run()
        +stop()
    }
    
    class MainWindow {
        -yolo_worker: YoloWorkerThread
        +start_detection()
        +stop_detection()
        +update_video_display()
    }
    
    QThread <|-- YoloWorkerThread
    MainWindow --> YoloWorkerThread : 创建和管理
```

### 模式2: 组合关系

```mermaid
classDiagram
    class QObject {
        +moveToThread()
        +connect()
        +emit()
    }
    
    class QThread {
        +start()
        +stop()
        +quit()
        +wait()
    }
    
    class YoloWorkerObject {
        -model_cfg: str
        -model_weights: str
        -classes_file: str
        -net: cv2.dnn_Net
        -video_source: str
        -_running: bool
        +load_model()
        +set_video_source()
        +run_task()
        +stop()
    }
    
    class MainWindow {
        -thread: QThread
        -yolo_worker: YoloWorkerObject
        +start_detection()
        +stop_detection()
        +update_video_display()
    }
    
    QObject <|-- YoloWorkerObject
    MainWindow --> QThread : 创建
    MainWindow --> YoloWorkerObject : 创建
    MainWindow --> QThread : moveToThread()
```

## 5. 信号流图对比

### 模式1信号流

```mermaid
flowchart LR
    A[YoloWorkerThread] -->|processed_frame_signal| B[MainWindow]
    A -->|status_update_signal| B
    A -->|error_signal| B
    A -->|finished| B
    
    B -->|start()| A
    B -->|stop()| A
    
    subgraph "线程内部"
        A --> C[run方法]
        C --> D[视频处理循环]
        D --> E[信号发送]
    end
```

### 模式2信号流

```mermaid
flowchart LR
    A[QThread] -->|started| B[YoloWorkerObject]
    B -->|processed_frame_signal| C[MainWindow]
    B -->|status_update_signal| C
    B -->|error_signal| C
    B -->|finished| C
    
    C -->|run_task()| B
    C -->|stop()| B
    C -->|quit()| A
    
    subgraph "线程控制"
        C -->|moveToThread| D[线程移动]
        A -->|finished| E[线程清理]
    end
```

## 6. 资源管理对比

### 模式1资源生命周期

```mermaid
stateDiagram-v2
    [*] --> 创建Worker对象
    创建Worker对象 --> 初始化模型
    初始化模型 --> 启动线程
    启动线程 --> 运行中
    运行中 --> 停止检测
    停止检测 --> 线程结束
    线程结束 --> 释放资源
    释放资源 --> [*]
    
    运行中 --> 异常处理
    异常处理 --> 释放资源
```

### 模式2资源生命周期

```mermaid
stateDiagram-v2
    [*] --> 创建QThread
    创建QThread --> 创建Worker对象
    创建Worker对象 --> moveToThread
    moveToThread --> 连接信号槽
    连接信号槽 --> 启动线程
    启动线程 --> 运行中
    运行中 --> 停止检测
    停止检测 --> 线程退出
    线程退出 --> 对象清理
    对象清理 --> [*]
    
    运行中 --> 异常处理
    异常处理 --> 线程退出
```

## 7. 性能特征对比

```mermaid
graph LR
    subgraph "模式1性能特征"
        A1[内存使用] --> A2[固定较高]
        B1[启动速度] --> B2[较快]
        C1[响应性] --> C2[一般]
        D1[资源清理] --> D2[相对复杂]
    end
    
    subgraph "模式2性能特征"
        E1[内存使用] --> E2[更灵活]
        F1[启动速度] --> F2[稍慢]
        G1[响应性] --> G2[更好]
        H1[资源清理] --> H2[更清晰]
    end
```

## 8. 使用场景决策树

```mermaid
flowchart TD
    A[开始选择线程模式] --> B{任务复杂度}
    
    B -->|简单| C{项目类型}
    B -->|复杂| D[推荐模式2]
    
    C -->|原型/学习| E[推荐模式1]
    C -->|生产环境| F[推荐模式2]
    
    D --> G{团队经验}
    G -->|PyQt专家| H[模式2]
    G -->|初学者| I[考虑模式1或培训]
    
    E --> J[快速实现]
    F --> K[长期维护]
    H --> L[最佳实践]
    I --> M[简单入手]
```

## 9. 代码结构对比

### 模式1代码组织

```mermaid
graph TB
    A[yolo_worker.py] --> B[YoloWorker类]
    B --> C[继承QThread]
    C --> D[重写run方法]
    D --> E[直接任务逻辑]
    
    F[main.py] --> G[MainWindow类]
    G --> H[创建Worker实例]
    H --> I[直接调用start/stop]
```

### 模式2代码组织

```mermaid
graph TB
    A[worker.py] --> B[YoloWorker类]
    B --> C[继承QObject]
    C --> D[任务方法]
    D --> E[信号槽通信]
    
    F[main.py] --> G[MainWindow类]
    G --> H[创建Thread和Worker]
    H --> I[moveToThread]
    I --> J[信号槽连接]
```

## 总结

这些图表清晰地展示了两种 QThread 使用模式的架构差异：

1. **模式1（继承QThread）**：简单直接，适合简单任务和快速开发
2. **模式2（QObject+moveToThread）**：更符合Qt设计理念，适合复杂应用和长期维护

选择哪种模式应该基于项目需求、团队经验和维护考虑来决定。