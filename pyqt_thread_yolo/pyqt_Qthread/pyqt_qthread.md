好的，我们来将之前的讨论和示例整合成一份完整、循序渐进的教学文档。

这份文档将从最基础的概念讲起，用生动的比喻帮助您建立直观的理解，然后通过三个由浅入深的示例，手把手带您掌握 `QThread` 的核心用法和最佳实践。

---

## 🧪 实验程序清单

本教程配套实验代码（按文档章节对应）：

### 核心示例 (已存在)
- **demo_1_basic.py**: 基础后台计数任务 (对应第3章示例1)
- **demo_2_and_3_extended.py**: 扩展下载和计算任务 (对应第3章示例2&3)

### 分类实验 (EXP_01-EXP_15)

#### 基础实验 (EXP_01-EXP_05)
- **EXP_01_Basic_Concept.py**: QThread基础概念演示
- **EXP_02_Standard_Worker.py**: 标准Worker模式完整实现
- **EXP_03_Signal_Connections.py**: 信号槽连接模式演示
- **EXP_04_Lifecycle_Management.py**: 线程生命周期管理
- **EXP_05_Common_Mistakes.py**: 常见错误做法对比

#### 进阶实验 (EXP_06-EXP_10)
- **EXP_06_Thread_Safety.py**: 线程安全与同步机制
- **EXP_07_Debugging_Tools.py**: 调试技巧和工具
- **EXP_08_Performance_Optimization.py**: 性能优化示例
- **EXP_09_File_Processing.py**: 文件处理实际场景
- **EXP_10_Network_Download.py**: 网络下载实际场景

#### 高级实验 (EXP_11-EXP_15)
- **EXP_11_Data_Analysis.py**: 数据分析场景
- **EXP_12_Thread_Pool.py**: 线程池管理
- **EXP_13_Enterprise_Features.py**: 企业级特性
- **EXP_14_Error_Handling.py**: 高级错误处理
- **EXP_15_Troubleshooting.py**: 故障排查工具

运行方式：
```bash
cd /Users/zhewu/other/pyqt_demo/pyqt_thread_yolo/pyqt_Qthread
python demo_1_basic.py                    # 运行核心示例1
python demo_2_and_3_extended.py           # 运行核心示例2&3
python EXP_XX_名称.py                      # 运行分类实验
```

---

## PyQt QThread 权威教学指南：从入门到实践

### 第1章：核心思想 - 为什么要使用多线程？

#### 1.1 问题的根源：恼人的“界面未响应”

想象一下，您的桌面应用程序有一个按钮，点击后需要执行一个5秒钟的复杂计算。如果您直接编写代码，会发生什么？

```python
# 这是一个糟糕的例子
def on_button_click():
    # 主线程开始忙于计算...
    result = perform_heavy_calculation() # <--- 程序在这里卡住5秒
    # ...计算完成，UI恢复
    update_ui(result)
```

在 `perform_heavy_calculation()` 运行时，整个程序都会被“冻结”。您将无法拖动窗口、无法点击其他按钮，甚至操作系统会提示“程序未响应”。

这是因为**UI更新**和**业务逻辑**都在同一个**主线程**中运行。主线程忙于计算，就无暇顾及界面的刷新和响应，导致了糟糕的用户体验。

#### 1.2 解决方案：UI 与任务分离

多线程的核心思想就是**任务分离**。我们可以把应用程序想象成一家高效运作的公司：

*   **UI主线程 (The CEO / 老板)**：
    *   **职责**：只负责与用户（客户）沟通、下达指令和展示最终成果。
    *   **黄金法则**：**CEO永远不能被具体业务缠身**。他必须时刻保持空闲，以便随时响应用户的新需求。

*   **工作线程 (The Specialist / 专家)**：
    *   **职责**：接收CEO的指令，在自己的“办公室”（后台线程）里埋头苦干，处理所有耗时、复杂的任务。
    *   **工作方式**：独立工作，不打扰CEO。

#### 1.3 核心沟通机制：信号槽 (Signal-Slot)

CEO如何安全地向专家下达指令，专家又如何向CEO汇报进度和结果呢？答案是PyQt的精髓——**信号槽机制**。

*   **它就像公司的内部通讯系统（邮件/通知）**：
    *   **信号 (Signal)**：当专家需要汇报时（如进度更新、任务完成、发生错误），他会**发出一个信号**（`emit` a signal）。
    *   **槽 (Slot)**：CEO预先定义好接收这些信号的方法（槽函数）。一旦信号发出，对应的方法就会被**自动、安全地**执行。

这个机制最神奇的地方在于，它能**自动处理线程切换**，确保您永远不会在错误的线程中操作UI，从而避免了绝大多数多线程编程的陷阱。

#### 1.4 高层架构总览



```mermaid
graph TB
    subgraph "UI主线程 CEO"
        UI[用户界面]
        UI -- 用户操作 --> MainWindow[主窗口]
    end

    subgraph "工作线程 专家"
        Worker[耗时任务对象]
    end

    %% 信号槽是沟通的桥梁
    MainWindow -- 创建并启动 --> WorkerThread[QThread 办公室]
    MainWindow -- 分配专家 --> Worker --> WorkerThread

    Worker -- 我有进度了 progress信号 --> MainWindow
    Worker -- 我做完了 finished信号 --> MainWindow
    Worker -- 出错了 error信号 --> MainWindow

    MainWindow -- 更新UI --> UI
```

---

### 第1.5章：可视化图示教学 - 让抽象概念变得直观

#### 🎯 设计理念
为编程初学者设计的可视化教学图示，通过生活化比喻、流程化展示和对比分析，帮助您建立清晰的PyQt多线程认知模型。

#### 📊 第一模块：基础概念认知图示

##### 1.5.1 单线程 vs 多线程：餐厅运营比喻

**场景设定：** 想象您的应用程序是一家餐厅，UI响应就像服务员接待客人，后台任务就像厨房制作美食。

```mermaid
graph TB
    subgraph "单线程餐厅 😰 问题场景"
        Chef[厨师一个人]
        Guest1[客人1 等待中...]
        Guest2[客人2 不耐烦...]
        Guest3[客人3 愤怒了!]

        Chef -- "既要接单又要做菜" --> Guest1
        Chef -- "忙不过来" --> Guest2
        Chef -- "完全顾不上" --> Guest3

        style Chef fill:#ffcccc
        style Guest1 fill:#ffffcc
        style Guest2 fill:#ffcc99
        style Guest3 fill:#ff9999
    end

    subgraph "多线程餐厅 😊 解决方案"
        Waiter[服务员<br/>UI主线程]
        Kitchen[厨房团队<br/>工作线程]
        GuestA[客人A 满意]
        GuestB[客人B 开心]
        GuestC[客人C 高兴]

        Waiter -- "热情接待" --> GuestA
        Waiter -- "快速下单" --> GuestB
        Waiter -- "及时服务" --> GuestC

        Waiter -- "传递订单" --> Kitchen
        Kitchen -- "制作完成" --> Waiter
        Waiter -- "上菜" --> GuestA
        Waiter -- "上菜" --> GuestB

        style Waiter fill:#ccffcc
        style Kitchen fill:#ccccff
        style GuestA fill:#ccffcc
        style GuestB fill:#ccffcc
        style GuestC fill:#ccffcc
    end
```

**💡 核心启示：**
- **单线程困境**：一个人既要接待客人又要做菜，结果就是所有人都等待
- **多线程优势**：服务员专注接待，厨房专注制作，客人体验极佳

##### 1.5.2 线程角色认知：CEO与专家团队

```mermaid
graph TB
    subgraph "主线程 CEO 🏢"
        CEO[CEO 总经理]
        subgraph "CEO职责"
            Duty1[📱 接待用户]
            Duty2[🎯 分配任务]
            Duty3[📊 展示结果]
            Duty4[⚡ 响应交互]
        end

        CEO -- 负责 --> Duty1
        CEO -- 负责 --> Duty2
        CEO -- 负责 --> Duty3
        CEO -- 负责 --> Duty4
    end

    subgraph "工作线程 专家团队 👥"
        Expert1[网络专家<br/>DownloadWorker]
        Expert2[计算专家<br/>CalculationWorker]
        Expert3[数据处理专家<br/>DataWorker]

        subgraph "专家职责"
            Work1[🌐 网络下载]
            Work2[🔬 科学计算]
            Work3[📈 数据分析]
        end

        Expert1 -- 专精 --> Work1
        Expert2 -- 专精 --> Work2
        Expert3 -- 专精 --> Work3
    end

    %% 通信桥梁
    CEO -- "📧 指派任务" --> Expert1
    CEO -- "📧 指派任务" --> Expert2
    CEO -- "📧 指派任务" --> Expert3

    Expert1 -- "📈 进度报告" --> CEO
    Expert2 -- "📈 进度报告" --> CEO
    Expert3 -- "📈 进度报告" --> CEO

    Expert1 -- "✅ 完成通知" --> CEO
    Expert2 -- "✅ 完成通知" --> CEO
    Expert3 -- "✅ 完成通知" --> CEO

    style CEO fill:#e1f5fe
    style Expert1 fill:#f3e5f5
    style Expert2 fill:#e8f5e8
    style Expert3 fill:#fff3e0
```

**🎯 角色分工解析：**
- **CEO (主线程)**：永远保持空闲，随时响应用户需求
- **专家 (工作线程)**：独立工作，专注处理特定类型任务
- **通信机制**：通过信号槽进行安全、异步的信息传递

#### 🔄 第二模块：技术原理展示图示

##### 1.5.3 QThread 生命周期四阶段流程

```mermaid
stateDiagram-v2
    [*] --> 创建阶段: new QThread()

    state 创建阶段 {
        [*] --> 初始化: 创建QThread对象
        初始化 --> 创建Worker: new Worker()
        创建Worker --> 建立连接: connect信号槽
        建立连接 --> 移动到线程: moveToThread()
    }

    创建阶段 --> 启动阶段: thread.start()

    state 启动阶段 {
        [*] --> 线程启动: 启动OS线程
        线程启动 --> 事件循环: 开始事件循环
        事件循环 --> 触发started: thread.started信号
        触发started --> 执行任务: worker.run_task()
    }

    启动阶段 --> 运行阶段: 任务执行中

    state 运行阶段 {
        [*] --> 处理数据: 执行业务逻辑
        处理数据 --> 发送进度: emit progress()
        发送进度 --> 继续处理: 下一步工作
        继续处理 --> 检查完成: 是否完成?
        检查完成 --> 发送进度: 未完成
        检查完成 --> 任务完成: 已完成
        任务完成 --> 发送完成: emit finished()
    }

    运行阶段 --> 结束阶段: 任务完成或异常

    state 结束阶段 {
        [*] --> 停止事件循环: thread.quit()
        停止事件循环 --> 等待结束: thread.wait()
        等待结束 --> 清理Worker: worker.deleteLater()
        清理Worker --> 清理线程: thread.deleteLater()
        清理线程 --> [*]
    }

    结束阶段 --> [*]: 全部清理完成

    note right of 运行阶段
        🔥 核心工作阶段
        - 在独立线程中执行
        - 通过信号与主线程通信
        - 主线程保持响应
    end note

    note right of 结束阶段
        🧹 重要清理阶段
        - 防止内存泄漏
        - 安全释放资源
        - 自动化管理
    end note
```

##### 1.5.4 moveToThread 机制深度解析

```mermaid
sequenceDiagram
    participant Main as 主线程
    participant ThreadObj as QThread对象
    participant WorkerObj as Worker对象
    participant WorkerThread as 工作线程
    participant MainUI as 主线程UI

    Note over Main,MainUI: 第一阶段：对象创建与配置
    Main->>ThreadObj: thread = QThread()
    Main->>WorkerObj: worker = Worker()

    Note over Main,WorkerObj: 第二阶段：关键移动操作
    Main->>WorkerObj: worker.moveToThread(thread)
    Note right of WorkerObj: 🔑 关键步骤：<br/>Worker的线程亲和性改变

    Note over Main,WorkerThread: 第三阶段：信号连接
    Main->>ThreadObj: connect(started, worker.run_task)
    Main->>WorkerObj: connect(finished, thread.quit)
    Main->>WorkerObj: connect(progress, update_ui)

    Note over Main,WorkerThread: 第四阶段：启动与执行
    Main->>ThreadObj: thread.start()
    ThreadObj->>WorkerThread: 启动新线程
    WorkerThread->>WorkerObj: 在新线程中执行run_task()

    Note over WorkerObj,MainUI: 第五阶段：跨线程通信
    loop 任务执行
        WorkerObj->>WorkerObj: 执行业务逻辑
        WorkerObj->>MainUI: emit progress(value)
        Note right of MainUI: 自动线程切换：<br/>槽函数在主线程执行
        MainUI->>MainUI: update_progress(value)
    end

    WorkerObj->>MainUI: emit finished()
    WorkerObj->>ThreadObj: thread.quit()
    ThreadObj->>WorkerThread: 结束线程
    WorkerObj->>WorkerObj: deleteLater()
    ThreadObj->>ThreadObj: deleteLater()
```

##### 1.5.5 信号槽跨线程通信机制

```mermaid
graph LR
    subgraph "工作线程 🔧"
        Worker[Worker对象]
        Signal1[progress信号]
        Signal2[finished信号]
        Signal3[error信号]

        Worker -- "发射信号" --> Signal1
        Worker -- "发射信号" --> Signal2
        Worker -- "发射信号" --> Signal3
    end

    subgraph "通信桥梁 🌉"
        EventLoop[Qt事件循环]
        ThreadSafe[线程安全机制]

        Signal1 -- "进入事件队列" --> EventLoop
        Signal2 -- "进入事件队列" --> EventLoop
        Signal3 -- "进入事件队列" --> EventLoop

        EventLoop -- "自动线程切换" --> ThreadSafe
    end

    subgraph "主线程 🖥️"
        Slot1[update_progress 槽函数]
        Slot2[task_finished 槽函数]
        Slot3[handle_error 槽函数]

        ThreadSafe -- "在主线程执行" --> Slot1
        ThreadSafe -- "在主线程执行" --> Slot2
        ThreadSafe -- "在主线程执行" --> Slot3

        Slot1 --> UI1[更新进度条]
        Slot2 --> UI2[更新状态]
        Slot3 --> UI3[显示错误]
    end

    style Worker fill:#ffeb3b
    style EventLoop fill:#4caf50
    style Slot1 fill:#2196f3
    style Slot2 fill:#2196f3
    style Slot3 fill:#2196f3
```

**⚡ 通信特点：**
- **异步性**：信号发射不阻塞当前执行
- **安全性**：自动处理线程切换，避免跨线程操作UI
- **可靠性**：Qt事件循环保证信号按序传递

#### ⚡ 第三模块：问题解决对比图示

##### 1.5.6 UI阻塞问题 vs 多线程解决方案

```mermaid
graph TB
    subgraph "❌ 单线程问题场景"
        subgraph "用户体验"
            UI_Frozen[界面冻结 ❄️]
            No_Response[无法响应 🚫]
            Frustrated[用户沮丧 😤]
        end

        subgraph "程序状态"
            MainThread_Busy[主线程忙碌]
            UI_Update_Block[UI更新被阻塞]
            User_Input_Block[用户输入被忽略]
        end

        MainThread_Busy --> UI_Update_Block
        MainThread_Busy --> User_Input_Block
        UI_Update_Block --> UI_Frozen
        User_Input_Block --> No_Response
        UI_Frozen --> Frustrated

        style UI_Frozen fill:#ff5252
        style No_Response fill:#ff5252
        style Frustrated fill:#ff5252
    end

    subgraph "✅ 多线程解决方案"
        subgraph "用户体验"
            UI_Smooth[界面流畅 🌊]
            Quick_Response[快速响应 ⚡]
            Happy_User[用户满意 😊]
        end

        subgraph "程序状态"
            MainThread_Free[主线程空闲]
            UI_Update_Normal[UI正常更新]
            Worker_Busy[工作线程忙碌]
        end

        MainThread_Free --> UI_Update_Normal
        Worker_Busy -.-> MainThread_Free
        UI_Update_Normal --> UI_Smooth
        UI_Smooth --> Quick_Response
        Quick_Response --> Happy_User

        style UI_Smooth fill:#4caf50
        style Quick_Response fill:#4caf50
        style Happy_User fill:#4caf50
    end
```

##### 1.5.7 错误做法 vs 正确做法对比

```mermaid
graph TB
    subgraph "❌ 错误做法：直接继承QThread"
        BadThread[BadWorkerThread]
        BadRun[run方法包含业务逻辑]
        BadProblems[
            问题：
            • 职责混合
            • 难以复用
            • 测试困难
            • 内存泄漏风险
        ]

        BadThread --> BadRun
        BadRun --> BadProblems

        style BadThread fill:#ffcdd2
        style BadRun fill:#ffcdd2
        style BadProblems fill:#ffcdd2
    end

    subgraph "✅ 正确做法：moveToThread模式"
        Manager[QThread 线程管理器]
        Worker[Worker 工作对象]
        SignalBridge[信号槽通信桥梁]
        Benefits[
            优势：
            • 职责清晰
            • 易于复用
            • 测试友好
            • 自动资源管理
        ]

        Manager -- "管理" --> Worker
        Worker -- "通过信号通信" --> SignalBridge
        SignalBridge --> Benefits

        style Manager fill:#c8e6c9
        style Worker fill:#c8e6c9
        style SignalBridge fill:#c8e6c9
        style Benefits fill:#c8e6c9
    end
```

#### 🛠️ 第四模块：实际应用场景图示

##### 1.5.8 下载任务完整执行流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant UI as 主窗口UI
    participant Main as 主线程
    participant Thread as QThread
    participant Worker as DownloadWorker
    participant Network as 网络服务

    User->>UI: 点击下载按钮
    UI->>Main: start_download_task()

    Note over Main,Worker: 初始化阶段
    Main->>Thread: 创建QThread
    Main->>Worker: 创建DownloadWorker
    Main->>Worker: moveToThread(thread)
    Main->>Thread: 连接信号槽
    Main->>Thread: thread.start()

    Note over Thread,Network: 下载执行阶段
    Thread->>Worker: 触发run_task()
    Worker->>Network: 发送HTTP请求
    Network-->>Worker: 返回数据流

    loop 下载进行中
        Worker->>Worker: 处理数据块
        Worker->>Main: emit progress(percent)
        Main->>UI: 更新进度条
    end

    Worker->>Main: emit finished()

    Note over Main,Thread: 清理阶段
    Main->>Thread: thread.quit()
    Thread->>Main: thread.finished信号
    Main->>Worker: worker.deleteLater()
    Main->>Thread: thread.deleteLater()

    Main->>UI: 显示完成状态
    UI->>User: 任务完成提示
```

##### 1.5.9 资源管理与安全退出流程

```mermaid
stateDiagram-v2
    [*] --> 运行状态: 程序正常启动

    运行状态 --> 用户关闭: 用户点击关闭按钮
    用户关闭 --> 检查任务: 有运行中的任务?

    检查任务 --> 无任务: 没有
    检查任务 --> 询问用户: 有任务运行

    询问用户 --> 强制退出: 用户选择强制退出
    询问用户 --> 取消关闭: 用户取消关闭

    强制退出 --> 停止任务: 发送停止信号
    停止任务 --> 等待结束: 等待线程结束
    等待结束 --> 检查超时: 是否超时?

    检查超时 --> 是: 超时
    检查超时 --> 否: 正常结束

    超时 --> 强制终止: terminate()
    强制终止 --> 最终清理: 清理资源
    正常结束 --> 最终清理: 清理资源

    最终清理 --> 程序退出: 安全退出
    取消关闭 --> 运行状态: 继续运行

    程序退出 --> [*]

    note right of 等待结束
        ⏰ 超时机制：<br/>
        - 避免无限等待<br/>
        - 设置合理超时时间<br/>
        - 超时后强制处理
    end note

    note right of 最终清理
        🧹 资源清理：<br/>
        - 断开信号连接<br/>
        - 释放线程对象<br/>
        - 防止内存泄漏
    end note
```

#### 📚 图示使用指南

##### 🎯 学习路径建议

1. **初学者路径**：从第一模块开始，通过生活比喻建立基础认知
2. **进阶开发者**：重点学习第二模块的技术原理
3. **问题排查**：使用第三模块对比常见错误
4. **实践应用**：参考第四模块的实际流程

##### 💡 图示说明

- **颜色编码**：🔴红色表示问题/错误，🟢绿色表示正确/解决方案，🔵蓝色表示技术组件
- **图标含义**：🏢主线程/管理，👥工作线程/专家，🌉通信机制，🔧技术细节
- **流程方向**：遵循从左到右、从上到下的阅读习惯

##### 🚀 学习效果

通过这些可视化图示，您将能够：
- **直观理解**抽象的多线程概念
- **清晰掌握**QThread的工作机制
- **快速识别**常见编程错误
- **自信应用**最佳实践方案

---

### 第2章：QThread 的正确使用姿势

一个非常重要的概念：我们**不应该**通过继承`QThread`并重写`run()`方法来执行任务。这是过时且不推荐的做法。

**正确的姿势（The Golden Rule）是 `moveToThread`：**

1.  **创建专家 (`Worker`)**: 编写一个继承自 `QObject` 的类，把所有耗时业务逻辑放在这个类的方法中。
2.  **创建办公室 (`QThread`)**: 实例化一个 `QThread` 对象。它本身不包含任何业务逻辑。
3.  **派驻专家 (`moveToThread`)**: 调用 `worker.moveToThread(thread)`，将专家对象“移动”到新的线程中。

从此，`worker` 对象的所有槽函数都将在那个新线程中执行，与主线程完全隔离。

---

### 第3章：动手实践 - 编码示例

#### 示例 1：基础的后台计数任务 (入门)

这个例子将完美展示如何将一个简单的耗时循环任务放到后台，并实时更新UI。

**架构图 (示例1)**
```mermaid
graph TB
    subgraph "UI主线程"
        MainWindow -- 控制 --> StartButton & StopButton
        MainWindow -- 更新 --> ProgressBar & StatusLabel
    end

    subgraph "工作线程"
        CounterWorker[计数专家 Worker]
    end

    StartButton -- 点击 --> MainWindow -- 启动 --> CounterWorker
    StopButton -- 点击 --> MainWindow -- 指令 --> CounterWorker

    CounterWorker -- progress(int)信号 --> MainWindow
    CounterWorker -- finished()信号 --> MainWindow
```

**BaseWorker 架构设计**

在重构版本中，我们引入了 `BaseWorker` 抽象基类来统一所有 Worker 的接口和行为。这个设计体现了几个重要的软件工程原则：

- **模板方法模式**：BaseWorker 定义了标准的执行流程和信号接口
- **代码复用**：所有具体的 Worker 都继承相同的基础功能
- **一致性保证**：统一的错误处理和进度报告机制

详细的类继承关系图请参考：[`class_relationships.md`](./class_relationships.md)

**代码 (`demo_1_basic.py`)**
```python
import sys
import time
from abc import ABC, abstractmethod
from typing import Optional
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton, QProgressBar, QLabel, QMessageBox
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot

class BaseWorker(QObject, ABC):
    """抽象基类，定义所有Worker的标准接口和通用行为"""

    # 标准化信号定义
    progress = pyqtSignal(int)      # 进度更新信号 (0-100)
    finished = pyqtSignal()        # 任务完成信号
    error = pyqtSignal(str)        # 错误信号

    def __init__(self) -> None:
        super().__init__()
        self._is_running = True     # 运行状态标志

    @abstractmethod
    @pyqtSlot()
    def run_task(self) -> None:
        """执行具体任务的抽象方法，子类必须实现"""
        pass

    @pyqtSlot()
    def stop(self) -> None:
        """停止任务执行"""
        self._is_running = False

    def _emit_progress(self, value: int, max_value: int = 100) -> None:
        """安全的进度发射方法"""
        percent = min(int((value / max_value) * 100), 100)
        self.progress.emit(percent)

    def _emit_error(self, message: str) -> None:
        """安全的错误发射方法"""
        print(f"[{self.__class__.__name__}] 错误: {message}")
        self.error.emit(message)

    def _emit_finished(self) -> None:
        """安全的完成发射方法"""
        print(f"[{self.__class__.__name__}] 任务完成")
        self.finished.emit()

# 步骤 1: 定义"计数专家"
class Worker(BaseWorker):
    """简单计数任务工作者 - 用于演示基础功能"""

    def __init__(self) -> None:
        super().__init__()

    @pyqtSlot()
    def run_task(self) -> None:
        """一个耗时的计数任务"""
        try:
            for i in range(1, 101):
                if not self._is_running:
                    self._emit_error("任务被用户中止")
                    return
                time.sleep(0.05)  # 模拟耗时操作
                self._emit_progress(i, 100)
            self._emit_finished()
        except Exception as e:
            self._emit_error(f"计数任务出错: {str(e)}")

# 步骤 2: 创建“CEO” - 主窗口
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("示例 1: QThread 基础")
        # ... (此处省略UI布局代码, 与之前Demo相同) ...
        self.startButton = QPushButton("开始计数")
        self.stopButton = QPushButton("停止")
        self.progressBar = QProgressBar()
        self.statusLabel = QLabel("请开始任务")
        layout = QVBoxLayout()
        layout.addWidget(self.startButton)
        layout.addWidget(self.stopButton)
        layout.addWidget(self.progressBar)
        layout.addWidget(self.statusLabel)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.startButton.clicked.connect(self.start_task)
        self.stopButton.clicked.connect(self.stop_task)
        self.stopButton.setEnabled(False)

        self.thread = None
        self.worker = None

    def start_task(self):
        """启动任务，带有重复启动保护"""
        # 检查是否已有任务在运行
        if hasattr(self, 'thread') and self.thread and self.thread.isRunning():
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.information(self, "提示", "任务正在运行中，请等待完成")
            return

        # 重置UI状态
        self.progressBar.setValue(0)
        self.statusLabel.setText("正在初始化...")

        # 创建线程和工作对象
        self.thread = QThread()
        self.worker = Worker()
        self.worker.moveToThread(self.thread)

        # 建立信号槽连接
        self.thread.started.connect(self.worker.run_task)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.task_finished)

        # 启动线程
        self.thread.start()

        # 更新UI状态
        self.startButton.setEnabled(False)
        self.stopButton.setEnabled(True)
        self.statusLabel.setText("正在计数...")

    def stop_task(self):
        if self.worker:
            self.worker.stop()

    def update_progress(self, value):
        self.progressBar.setValue(value)

    def task_finished(self):
        self.statusLabel.setText("任务完成或已中止！")
        self.startButton.setEnabled(True)
        self.stopButton.setEnabled(False)

# 步骤 3: 运行程序
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
```

**剖析与学习要点**:
*   **职责分离**：`Worker`类只关心计数逻辑，`MainWindow`类只关心UI和线程管理。
*   **生命周期管理**：通过连接`finished`信号到`quit`, `deleteLater`，我们确保了线程和工作对象在任务结束后被安全地销毁，防止了内存泄漏。
*   **UI流畅性**：运行程序，在计数时拖动窗口或进行其他操作，您会发现UI如丝般顺滑。

---

#### 示例 2 & 3：扩展为专业团队 (进阶)

现在，公司业务扩展了，我们需要处理不同类型的任务：网络下载（I/O密集型）和科学计算（CPU密集型）。我们需要招聘两位新专家。

**架构图 (示例2 & 3)**
```mermaid
graph TD
    subgraph "UI主线程 (CEO)"
        MainWindow
        MainWindow -- 指派任务 --> DownloadButton & CalculateButton
    end

    subgraph "工作线程池 (专家团队)"
        subgraph "网络部"
            DownloadWorker
        end
        subgraph "科研部"
            CalculationWorker
        end
    end

    DownloadButton -- 点击 --> MainWindow -- 创建并启动 --> DownloadWorker
    CalculateButton -- 点击 --> MainWindow -- 创建并启动 --> CalculationWorker
    
    DownloadWorker -- 报告(progress/finished/error) --> MainWindow
    CalculationWorker -- 报告(progress/finished/error) --> MainWindow

    MainWindow -- 更新UI --> ProgressBar & StatusLabel
```

**高层架构设计**

为了更好地理解 `demo_2_and_3_extended.py` 的复杂架构，我们创建了专门的高层架构图文档：
- **高层架构总览**：[`demo_2_and_3_architecture.md`](./demo_2_and_3_architecture.md)
- **类关系详细分析**：[`class_relationships.md`](./class_relationships.md)

这个扩展示例展示了企业级的多线程架构设计，包含：
- **任务管理层**：统一的任务启动和管理机制
- **Worker 工厂模式**：动态创建不同类型的工作者
- **跨线程通信层**：信号总线确保线程安全
- **完整的生命周期管理**：从创建到销毁的全流程控制

**代码 (`demo_2_and_3_extended.py`)**

*运行前请确保已安装 `requests` 库 (`pip install requests`)*

```python
import sys
import time
import requests
from abc import ABC, abstractmethod
from typing import Optional
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QProgressBar, QLabel, QMessageBox
)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot

class BaseWorker(QObject, ABC):
    """抽象基类，定义所有Worker的标准接口和通用行为"""

    # 标准化信号定义
    progress = pyqtSignal(int)      # 进度更新信号 (0-100)
    finished = pyqtSignal()        # 任务完成信号
    error = pyqtSignal(str)        # 错误信号

    def __init__(self) -> None:
        super().__init__()
        self._is_running = True     # 运行状态标志

    @abstractmethod
    @pyqtSlot()
    def run_task(self) -> None:
        """执行具体任务的抽象方法，子类必须实现"""
        pass

    @pyqtSlot()
    def stop(self) -> None:
        """停止任务执行"""
        self._is_running = False

    def _emit_progress(self, value: int, max_value: int = 100) -> None:
        """安全的进度发射方法"""
        percent = min(int((value / max_value) * 100), 100)
        self.progress.emit(percent)

    def _emit_error(self, message: str) -> None:
        """安全的错误发射方法"""
        print(f"[{self.__class__.__name__}] 错误: {message}")
        self.error.emit(message)

    def _emit_finished(self) -> None:
        """安全的完成发射方法"""
        print(f"[{self.__class__.__name__}] 任务完成")
        self.finished.emit()

class DownloadWorker(BaseWorker):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, url: str):
        super().__init__()
        # 参数验证
        if not url or not isinstance(url, str):
            raise ValueError("URL必须是非空字符串")

        self._url = url
        self._is_running = True
        self._max_size = 100 * 1024 * 1024  # 100MB限制

    @pyqtSlot()
    def run_task(self):
        """执行下载任务，带有安全检查"""
        try:
            with requests.get(self._url, stream=True, timeout=30) as r:
                r.raise_for_status()

                # 检查响应类型
                content_type = r.headers.get('content-type', '')
                if not content_type.startswith(('application/', 'image/')):
                    self.error.emit("不支持的文件类型")
                    return

                total_size = int(r.headers.get('content-length', 0))
                if total_size > self._max_size:
                    self.error.emit("文件过大，超过限制")
                    return

                downloaded_size = 0
                for chunk in r.iter_content(chunk_size=8192):
                    if not self._is_running:
                        self.error.emit("下载被用户中止")
                        return

                    downloaded_size += len(chunk)

                    # 检查下载大小限制
                    if downloaded_size > self._max_size:
                        self.error.emit("下载大小超过限制")
                        return

                    if total_size > 0:
                        percent = min(int((downloaded_size / total_size) * 100), 100)
                        self.progress.emit(percent)

                if self._is_running:
                    self.progress.emit(100)
                    self.finished.emit()

        except requests.exceptions.Timeout:
            self.error.emit("下载超时")
        except requests.exceptions.ConnectionError:
            self.error.emit("网络连接错误")
        except requests.exceptions.RequestException as e:
            self.error.emit(f"下载失败: {str(e)}")
        except Exception as e:
            self.error.emit("下载过程中发生未知错误")

    def stop(self):
        """停止下载任务"""
        self._is_running = False

class CalculationWorker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, max_number: int):
        super().__init__()
        # 参数验证
        if not isinstance(max_number, int) or max_number < 2:
            raise ValueError("max_number必须是大于等于2的整数")

        if max_number > 10_000_000:  # 1000万限制
            raise ValueError("max_number过大，可能导致计算时间过长")

        self._max_number = max_number
        self._is_running = True
        self._prime_count = 0

    @pyqtSlot()
    def run_task(self):
        """执行质数计算任务"""
        try:
            self._prime_count = 0
            progress_interval = max(self._max_number // 100, 1)  # 1%的进度间隔

            for num in range(2, self._max_number + 1):
                if not self._is_running:
                    self.error.emit("计算被用户中止")
                    return

                if self.is_prime(num):
                    self._prime_count += 1

                # 定期更新进度
                if num % progress_interval == 0:
                    percent = min(int((num / self._max_number) * 100), 100)
                    self.progress.emit(percent)

            if self._is_running:
                self.progress.emit(100)
                self.finished.emit()

        except MemoryError:
            self.error.emit("内存不足，计算范围过大")
        except Exception as e:
            self.error.emit(f"计算过程中发生错误: {str(e)}")

    def is_prime(self, n: int) -> bool:
        """优化的质数判断算法"""
        if n <= 1:
            return False
        if n <= 3:
            return True
        if n % 2 == 0 or n % 3 == 0:
            return False

        i = 5
        w = 2
        while i * i <= n:
            if n % i == 0:
                return False
            i += w
            w = 6 - w

        return True

    def get_prime_count(self) -> int:
        """获取计算出的质数数量"""
        return self._prime_count

    def stop(self):
        """停止计算任务"""
        self._is_running = False
        
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("示例 2 & 3: QThread 扩展")
        # ... (此处省略UI布局代码, 与上一回答相同) ...
        self.downloadButton = QPushButton("开始下载 (I/O密集型)")
        self.calculateButton = QPushButton("开始计算 (CPU密集型)")
        self.stopButton = QPushButton("停止当前任务")
        self.progressBar = QProgressBar()
        self.statusLabel = QLabel("请选择一个任务开始")
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.downloadButton)
        button_layout.addWidget(self.calculateButton)
        main_layout = QVBoxLayout()
        main_layout.addLayout(button_layout)
        main_layout.addWidget(self.stopButton)
        main_layout.addWidget(self.progressBar)
        main_layout.addWidget(self.statusLabel)
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        self.downloadButton.clicked.connect(self.start_download_task)
        self.calculateButton.clicked.connect(self.start_calculation_task)
        self.stopButton.clicked.connect(self.stop_task)
        self.stopButton.setEnabled(False)
        self.thread = None
        self.worker = None

    def start_generic_task(self, worker_class, *args):
        """启动通用任务，带有重复启动保护"""
        # 检查是否已有任务在运行
        if hasattr(self, 'thread') and self.thread and self.thread.isRunning():
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.information(self, "提示", "任务正在运行中，请等待完成")
            return

        # 重置UI状态
        self.progressBar.setValue(0)
        self.statusLabel.setText("正在初始化...")

        # 创建线程和工作对象
        self.thread = QThread()
        self.worker = worker_class(*args)
        self.worker.moveToThread(self.thread)

        # 建立信号槽连接
        self.thread.started.connect(self.worker.run_task)
        self.worker.finished.connect(self.task_finished)
        self.worker.progress.connect(self.update_progress)
        self.worker.error.connect(self.task_error)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.clear_thread_references)

        # 启动线程
        self.thread.start()
        self.set_ui_for_task(True)
        
    def start_download_task(self):
        url = "https://speed.hetzner.de/100MB.bin"
        self.start_generic_task(DownloadWorker, url)

    def start_calculation_task(self):
        max_num = 100000
        self.start_generic_task(CalculationWorker, max_num)

    def stop_task(self):
        if self.worker:
            self.worker.stop()

    def update_progress(self, value):
        self.progressBar.setValue(value)

    def task_finished(self):
        self.statusLabel.setText("任务成功完成！")
        self.set_ui_for_task(False)

    def task_error(self, message):
        self.statusLabel.setText(f"任务失败: {message}")
        self.set_ui_for_task(False)
        if self.thread and self.thread.isRunning():
            self.thread.quit()

    def set_ui_for_task(self, is_running):
        self.downloadButton.setEnabled(not is_running)
        self.calculateButton.setEnabled(not is_running)
        self.stopButton.setEnabled(is_running)
        if not is_running:
            self.progressBar.setValue(0)

    def clear_thread_references(self):
        self.thread = None
        self.worker = None

    def closeEvent(self, event):
        """安全的应用关闭处理"""
        from PyQt5.QtWidgets import QMessageBox

        # 如果有任务正在运行，询问用户
        if self.thread and self.thread.isRunning():
            reply = QMessageBox.question(
                self, '确认退出',
                '任务正在运行中，是否强制退出？\n强制退出可能导致数据丢失。',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # 优雅停止任务
                self.stop_task()

                # 等待任务结束，但设置超时
                if self.thread and self.thread.isRunning():
                    self.thread.quit()
                    if not self.thread.wait(2000):  # 2秒超时
                        # 超时后强制终止
                        self.thread.terminate()
                        self.thread.wait(1000)
            else:
                event.ignore()  # 用户取消退出
                return

        # 正常关闭
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
```

**BaseWorker 统一架构的优势**:

重构后的代码采用了 `BaseWorker` 抽象基类设计，带来了以下重要改进：

1. **模板方法模式**：BaseWorker 定义了标准的执行流程和信号接口，所有具体Worker继承相同的基础功能
2. **代码一致性**：统一的错误处理（`_emit_error`）、进度报告（`_emit_progress`）和完成通知（`_emit_finished`）机制
3. **类型安全**：使用抽象方法强制子类实现 `run_task()`，确保接口完整性
4. **易于扩展**：新增Worker类型只需继承BaseWorker即可获得所有标准功能

**剖析与进阶学习要点**:

1.  **参数传递 (`__init__`)**: CEO在招聘专家时（`worker = worker_class(*args)`），通过构造函数将具体的任务指令（URL、计算范围）传递给他们。这是最直接、最安全的参数传递方式。

2.  **错误处理 (`error` 信号)**: 专家在工作中可能会遇到困难（如网络超时）。他们不再是简单地崩溃，而是通过`error`信号向CEO发送"错误报告"。CEO有专门的`task_error`槽来接收报告，并清晰地告知用户问题所在。

3.  **代码复用 (`start_generic_task`)**: CEO将"招聘、派驻、建立通讯"这一套标准流程封装成了一个通用方法。无论是招聘网络专家还是计算专家，都调用此方法，大大减少了重复代码，提高了可维护性。

4. **设计模式体现**：
   - **工厂模式**：`start_generic_task` 动态创建不同类型的Worker
   - **观察者模式**：通过信号槽机制实现跨线程通信
   - **模板方法模式**：BaseWorker定义标准执行流程

详细的架构分析请参考：
- **类继承关系图**：[`class_relationships.md`](./class_relationships.md)
- **高层架构设计**：[`demo_2_and_3_architecture.md`](./demo_2_and_3_architecture.md)

---

### 第4章：深度技术分析 - QThread 机制解析

#### 4.1 QThread 类的本质解析

**核心认知突破**：QThread 不是一个工作执行者，而是一个线程管理器。这是理解 QThread 的关键。

```python
# 错误认知：QThread 是工作线程
class BadWorkerThread(QThread):
    def run(self):
        # 业务逻辑与线程管理耦合 ❌
        heavy_work()

# 正确认知：QThread 是线程管理器
thread = QThread()          # 管理器
worker = Worker()           # 工作者
worker.moveToThread(thread) # 派驻工作者到管理器
```

**深层原理**：
- QThread 对象本身存在于创建它的线程中（通常是主线程）
- QThread 管理一个独立的操作系统线程
- QThread 提供事件循环，但不执行具体的业务逻辑
- 这种设计实现了**控制者与执行者的分离**

#### 4.2 生命周期管理的精妙设计

**三层生命周期管理**：
```python
# 第一层：QThread 生命周期
thread.start() → running → thread.finished() → thread.quit()

# 第二层：Worker 生命周期
worker = Worker() → worker.moveToThread(thread) →
worker.run_task() → worker.finished.emit() → worker.deleteLater()

# 第三层：连接关系生命周期
connect_signals() → task_execution() → auto_disconnect() → cleanup()
```

**关键洞察**：每个层次都有明确的起点和终点，通过信号槽机制自动流转，避免了手动管理带来的错误。

#### 4.3 Worker 类的设计哲学

**继承 QObject 的深层原因**：
```python
class Worker(QObject):  # ✅ 继承 QObject
    progress = pyqtSignal(int)  # 信号定义
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._is_running = True

    @pyqtSlot()  # 槽装饰器，确保线程安全
    def run_task(self):
        # 纯业务逻辑，不涉及线程管理
        for i in range(100):
            if not self._is_running:
                break
            self.progress.emit(i)  # 安全的跨线程通信
        self.finished.emit()
```

**设计优势**：
- **职责单一**：Worker 只关心业务逻辑，不关心线程管理
- **可复用性**：同一个 Worker 可以在不同线程中使用
- **测试友好**：可以直接测试 Worker 的业务逻辑，无需创建线程
- **信号槽支持**：继承 QObject 才能使用 Qt 的信号槽机制

#### 4.4 交互机制的深度剖析

**moveToThread 的魔法**：
```python
# demo_1_basic.py:172-183 的关键代码
def start_task(self):
    self.thread = QThread()
    self.worker = Worker()
    self.worker.moveToThread(self.thread)  # 🔑 关键一步

    # 建立信号槽连接
    self.thread.started.connect(self.worker.run_task)  # 线程启动时执行任务
    self.worker.finished.connect(self.thread.quit)     # 任务完成时退出线程
```

**内部机制解析**：
1. **线程亲和性变更**：`moveToThread()` 改变了 Worker 对象的线程亲和性
2. **事件循环绑定**：Worker 的槽函数现在在新线程的事件循环中执行
3. **自动线程切换**：信号槽自动处理跨线程通信

**信号槽的线程安全性**：
```python
# 工作线程中（Worker）
self.progress.emit(i)        # 发射信号
self.finished.emit()         # 发射完成信号

# 主线程中（MainWindow）
@pyqtSlot(int)
def update_progress(self, value):  # 自动在主线程执行
    self.progressBar.setValue(value)  # 安全的UI操作
```

#### 4.5 架构模式分析

**跨线程观察者模式**：
```
┌─────────────┐    信号槽通信    ┌─────────────┐
│  MainWindow │ ←────────────→ │   Worker    │
│  (观察者)    │                │  (被观察者)  │
└─────────────┘                └─────────────┘
       │                               │
       │ 管理关系                       │ 执行环境
       ↓                               ↓
┌─────────────┐                ┌─────────────┐
│   QThread   │ ─────────────→ │ OS Thread   │
│  (管理者)    │   提供环境      │ (实际线程)   │
└─────────────┘                └─────────────┘
```

**模式特点**：
- **观察者**：MainWindow 观察 Worker 的状态变化
- **被观察者**： Worker 通过信号通知状态变化
- **代理**：QThread 为 Worker 提供跨线程执行环境

#### 4.6 对比分析：正确 vs 错误的做法

| 对比维度 | moveToThread 模式 | 继承 QThread 模式 |
|---------|-----------------|------------------|
| **职责分离** | ✅ 清晰分离 | ❌ 职责混合 |
| **代码复用** | ✅ Worker 可复用 | ❌ 耦合严重 |
| **测试便利** | ✅ 可直接测试 Worker | ❌ 需要创建线程测试 |
| **错误处理** | ✅ 统一的信号槽机制 | ❌ 复杂的线程错误处理 |
| **内存管理** | ✅ 自动资源清理 | ❌ 容易出现内存泄漏 |

#### 4.7 最佳实践路径

**第一步：设计 Worker 类**
```python
class Worker(QObject):
    # 1. 定义信号（通信接口）
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    # 2. 状态管理
    def __init__(self):
        super().__init__()
        self._is_running = True

    # 3. 业务逻辑（槽方法）
    @pyqtSlot()
    def run_task(self):
        try:
            # 执行具体业务逻辑
            for i in range(100):
                if not self._is_running:
                    break
                self.progress.emit(i)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))
```

**第二步：集成到主窗口**
```python
class MainWindow(QMainWindow):
    def start_task(self):
        # 1. 创建对象
        self.thread = QThread()
        self.worker = Worker()

        # 2. 移动到线程
        self.worker.moveToThread(self.thread)

        # 3. 建立连接
        self.thread.started.connect(self.worker.run_task)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.cleanup)

        # 4. 启动线程
        self.thread.start()

    def cleanup(self):
        # 自动清理资源
        self.thread.quit()
        self.thread.wait()
        self.thread = None
        self.worker = None
```

#### 4.8 陷阱避免：常见错误及解决方案

**错误1：在工作线程中直接操作UI**
```python
# ❌ 错误做法
def run_task(self):
    self.label.setText("更新中")  # 跨线程UI操作

# ✅ 正确做法
def run_task(self):
    self.update_text.emit("更新中")  # 发射信号

@pyqtSlot(str)
def update_text(self, text):
    self.label.setText(text)  # 在主线程中更新UI
```

**错误2：忘记资源清理**
```python
# ❌ 错误做法
def start_task(self):
    thread = QThread()
    worker = Worker()
    worker.moveToThread(thread)
    thread.start()  # 没有清理机制

# ✅ 正确做法
def start_task(self):
    self.thread = QThread()
    self.worker = Worker()
    self.worker.moveToThread(self.thread)

    # 建立清理连接
    self.worker.finished.connect(self.thread.quit)
    self.worker.finished.connect(self.worker.deleteLater)
    self.thread.finished.connect(self.thread.deleteLater)

    self.thread.start()
```

#### 4.9 核心思维模式总结

**三方协作模型**：
- **MainWindow (控制器)**：负责UI管理和任务调度
- **Worker (执行者)**：负责业务逻辑执行
- **QThread (管理者)**：负责线程环境提供和生命周期管理

**设计原则**：
1. **单一职责原则**：每个类都有明确的单一职责
2. **依赖倒置原则**：高层模块不依赖低层模块，都依赖抽象
3. **开闭原则**：对扩展开放，对修改封闭
4. **接口隔离原则**：通过信号槽定义清晰的接口

---

### 第6章：高级主题与最佳实践

**注意：本章内容为实际应用中的高级技巧和最佳实践，不涉及Qt的内部实现细节。**

#### 6.1 moveToThread 深度理解与正确使用

**核心概念**：
- `moveToThread()` 改变对象的线程亲和性（Thread Affinity）
- 被移动对象的所有槽函数将在新线程的事件循环中执行
- 信号槽机制自动处理跨线程通信，确保线程安全

**实际应用模式**：
```python
def setup_worker_system(self):
    # 标准的Worker系统设置模式
    self.thread = QThread()
    self.worker = Worker(task_data)

    # 关键一步：将Worker移动到新线程
    self.worker.moveToThread(self.thread)

    # 建立通信桥梁
    self.thread.started.connect(self.worker.execute)
    self.worker.finished.connect(self.handle_result)
    self.worker.error.connect(self.handle_error)

    # 清理连接
    self.worker.finished.connect(self.thread.quit)
    self.worker.finished.connect(self.worker.deleteLater)
    self.thread.finished.connect(self.thread.deleteLater)

    # 启动系统
    self.thread.start()
```

#### 6.2 线程安全与同步机制

**互斥锁保护共享资源**：
```python
from PyQt5.QtCore import QMutex, QMutexLocker

class ThreadSafeCounter(QObject):
    progress = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self._mutex = QMutex()
        self._count = 0

    @pyqtSlot(int)
    def increment(self, value):
        with QMutexLocker(self._mutex):
            self._count += value
            self.progress.emit(self._count)
```

**读写锁优化性能**：
```python
from PyQt5.QtCore import QReadWriteLock, QReadLocker, QWriteLocker

class ThreadSafeDataStore(QObject):
    def __init__(self):
        super().__init__()
        self._lock = QReadWriteLock()
        self._data = {}

    def read_data(self, key):
        with QReadLocker(self._lock):
            return self._data.get(key)

    def write_data(self, key, value):
        with QWriteLocker(self._lock):
            self._data[key] = value
```

#### 6.3 健壮的错误处理机制

**分层错误处理策略**：
```python
import logging

class RobustWorker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)
    critical_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._is_running = True
        self._retry_count = 0
        self._max_retries = 3
        self.logger = logging.getLogger(__name__)

    @pyqtSlot()
    def execute(self):
        try:
            self._perform_task_with_retry()
        except CriticalError as e:
            self.logger.critical(f"Critical error: {e}")
            self.critical_error.emit("严重错误，任务已停止")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}", exc_info=True)
            self.error.emit("执行过程中发生错误")
        finally:
            self.finished.emit()

    def _perform_task_with_retry(self):
        while self._is_running and self._retry_count < self._max_retries:
            try:
                self._perform_task()
                return  # 成功完成
            except RecoverableError as e:
                self._retry_count += 1
                self.logger.warning(f"Retry {self._retry_count}/{self._max_retries}: {e}")
                time.sleep(1)  # 等待后重试
```

#### 6.4 资源管理与性能优化

**内存优化的大数据处理**：
```python
class MemoryOptimizedWorker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self, chunk_size=1024*1024):  # 1MB chunks
        super().__init__()
        self.chunk_size = chunk_size
        self._is_running = True

    @pyqtSlot(object)
    def process_large_data(self, data):
        """分块处理大数据，避免内存爆炸"""
        total_size = len(data)
        processed_size = 0

        for i in range(0, total_size, self.chunk_size):
            if not self._is_running:
                break

            # 处理数据块
            chunk = data[i:i + self.chunk_size]
            result = self._process_chunk(chunk)

            # 及时释放内存
            del chunk

            processed_size += len(result)
            progress = int((processed_size / total_size) * 100)
            self.progress.emit(progress)

        self.finished.emit()
```

**线程池管理模式**：
```python
from PyQt5.QtCore import QThreadPool, QRunnable

class WorkerTask(QRunnable):
    def __init__(self, worker_class, *args, **kwargs):
        super().__init__()
        self.worker_class = worker_class
        self.args = args
        self.kwargs = kwargs

    def run(self):
        worker = self.worker_class(*self.args, **self.kwargs)
        worker.execute()

class TaskManager(QObject):
    def __init__(self):
        super().__init__()
        self.thread_pool = QThreadPool.globalInstance()
        self.thread_pool.setMaxThreadCount(4)  # 限制线程数量

    def submit_task(self, worker_class, *args, **kwargs):
        task = WorkerTask(worker_class, *args, **kwargs)
        self.thread_pool.start(task)
```

#### 6.5 调试与监控技巧

**线程状态监控**：
```python
class ThreadMonitor(QObject):
    status_update = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.monitored_threads = {}
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_status)
        self.timer.start(1000)  # 每秒更新

    def add_thread(self, name, thread):
        self.monitored_threads[name] = {
            'thread': thread,
            'start_time': time.time()
        }

    def _update_status(self):
        status_info = {}
        for name, info in self.monitored_threads.items():
            thread = info['thread']
            status_info[name] = {
                'running': thread.isRunning(),
                'finished': thread.isFinished(),
                'runtime': time.time() - info['start_time']
            }
        self.status_update.emit(status_info)
```

**性能分析工具**：
```python
import time
from collections import defaultdict

class SimpleProfiler(QObject):
    def __init__(self):
        super().__init__()
        self.metrics = defaultdict(list)

    def start_timer(self, name):
        self.metrics[f"{name}_start"].append(time.time())

    def end_timer(self, name):
        if self.metrics[f"{name}_start"]:
            start_time = self.metrics[f"{name}_start"].pop()
            duration = time.time() - start_time
            self.metrics[f"{name}_duration"].append(duration)

    def get_average_time(self, name):
        durations = self.metrics[f"{name}_duration"]
        return sum(durations) / len(durations) if durations else 0
```

#### 6.6 常见陷阱与解决方案

**陷阱1：在工作线程中操作UI**
```python
# ❌ 错误做法
def do_work(self):
    self.label.setText("处理中...")  # 跨线程UI操作

# ✅ 正确做法
def do_work(self):
    self.update_text.emit("处理中...")

@pyqtSlot(str)
def update_text(self, text):
    self.label.setText(text)  # 在主线程中更新UI
```

**陷阱2：忘记处理线程清理**
```python
# ❌ 危险做法
def start_task(self):
    thread = QThread()
    worker = Worker()
    worker.moveToThread(thread)
    thread.start()  # 没有清理机制

# ✅ 安全做法
def start_task(self):
    self.thread = QThread()
    self.worker = Worker()
    self.worker.moveToThread(self.thread)

    # 建立清理链
    self.worker.finished.connect(self.thread.quit)
    self.worker.finished.connect(self.worker.deleteLater)
    self.thread.finished.connect(self.thread.deleteLater)
    self.thread.finished.connect(self._cleanup_resources)

    self.thread.start()

def _cleanup_resources(self):
    self.thread = None
    self.worker = None
```

**陷阱3：阻塞主线程的wait操作**
```python
# ❌ 危险做法
def closeEvent(self, event):
    if self.thread and self.thread.isRunning():
        self.thread.wait()  # 阻塞主线程！

# ✅ 安全做法
def closeEvent(self, event):
    if self.thread and self.thread.isRunning():
        self.thread.quit()
        if not self.thread.wait(2000):  # 添加超时
            self.thread.terminate()  # 强制终止
            self.thread.wait(1000)
    event.accept()
```

#### 6.7 企业级应用考虑

**配置管理**：
```python
import json
from pathlib import Path

class ConfigManager:
    def __init__(self, config_file="config.json"):
        self.config_file = Path(config_file)
        self.config = self._load_config()

    def _load_config(self):
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return self._get_default_config()

    def get_thread_pool_size(self):
        return self.config.get('thread_pool_size', 4)

    def get_max_retry_count(self):
        return self.config.get('max_retry_count', 3)
```

**日志系统集成**：
```python
import logging
from logging.handlers import RotatingFileHandler

class WorkerLogger:
    def __init__(self, name="worker", log_file="worker.log"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)

        # 文件处理器
        file_handler = RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5
        )
        file_handler.setLevel(logging.INFO)

        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)

        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
```

#### 6.8 现代Python特性集成

**类型注解支持**：
```python
from typing import Optional, Dict, Any, Callable
from PyQt5.QtCore import pyqtSignal, QObject

class TypedWorker(QObject):
    # 类型化的信号定义
    progress = pyqtSignal(int)
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config
        self._callback: Optional[Callable] = None

    def set_callback(self, callback: Callable[[int], None]) -> None:
        self._callback = callback

    @pyqtSlot()
    def execute(self) -> None:
        """执行任务，带类型注解"""
        try:
            result = self._process_data()
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))
```

**上下文管理器支持**：
```python
from contextlib import contextmanager

class ThreadManager:
    @contextmanager
    def managed_worker(self, worker_class, *args, **kwargs):
        """上下文管理的Worker生命周期"""
        thread = QThread()
        worker = worker_class(*args, **kwargs)
        worker.moveToThread(thread)

        try:
            yield worker
        finally:
            if thread.isRunning():
                thread.quit()
                thread.wait(3000)
            thread.deleteLater()
            worker.deleteLater()
```

#### 6.9 总结与最佳实践清单

**✅ 推荐做法**：
1. 始终使用 `moveToThread` 而非继承 `QThread`
2. Worker 必须继承 `QObject` 并定义清晰的信号槽接口
3. 在工作线程中只发射信号，不直接操作UI
4. 建立完整的清理连接链，防止资源泄漏
5. 使用互斥锁保护共享数据
6. 实现重试机制和优雅的错误处理
7. 添加日志记录和性能监控
8. 使用类型注解提高代码可维护性

**❌ 禁止做法**：
1. 在工作线程中直接操作UI控件
2. 在主线程中调用 `wait()` 方法
3. 忘记处理异常和资源清理
4. 使用无限循环而没有退出机制
5. 硬编码配置参数，缺少配置管理
6. 忽略线程安全问题

通过掌握这些高级技巧和最佳实践，您将能够构建出企业级的、健壮的PyQt多线程应用程序。

---

### 第7章：常见问题与故障排查

#### 7.1 线程同步问题详解

**问题1：竞态条件**
```python
# ❌ 危险的代码：多个线程同时修改共享变量
class UnsafeCounter(QObject):
    def __init__(self):
        super().__init__()
        self._count = 0  # 非线程安全

    @pyqtSlot()
    def increment(self):
        # 多个线程同时调用会导致数据不一致
        self._count += 1

# ✅ 安全的解决方案
from PyQt5.QtCore import QMutex, QMutexLocker

class SafeCounter(QObject):
    progress = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self._mutex = QMutex()  # 互斥锁
        self._count = 0

    @pyqtSlot()
    def increment(self):
        with QMutexLocker(self._mutex):  # 自动加锁和解锁
            self._count += 1
            self.progress.emit(self._count)
```

**问题2：死锁**
```python
# ❌ 可能导致死锁的代码
class DeadlockExample(QObject):
    def __init__(self):
        super().__init__()
        self._mutex1 = QMutex()
        self._mutex2 = QMutex()

    def method1(self):
        self._mutex1.lock()
        # 如果此时另一个线程调用method2()，可能死锁
        self._mutex2.lock()
        # ... 业务逻辑
        self._mutex2.unlock()
        self._mutex1.unlock()

    def method2(self):
        self._mutex2.lock()
        self._mutex1.lock()
        # ... 业务逻辑
        self._mutex1.unlock()
        self._mutex2.unlock()

# ✅ 避免死锁的解决方案
class NoDeadlockExample(QObject):
    def __init__(self):
        super().__init__()
        self._mutex1 = QMutex()
        self._mutex2 = QMutex()

    def method1(self):
        # 总是按照固定顺序获取锁
        if id(self._mutex1) < id(self._mutex2):
            first, second = self._mutex1, self._mutex2
        else:
            first, second = self._mutex2, self._mutex1

        first.lock()
        second.lock()
        # ... 业务逻辑
        second.unlock()
        first.unlock()
```

#### 7.2 调试技巧与工具

**技巧1：线程ID追踪**
```python
import threading
from PyQt5.QtCore import QThread, QThread.currentThread

class DebugWorker(QObject):
    progress = pyqtSignal(str, int)

    @pyqtSlot()
    def execute(self):
        # 记录线程信息
        current_thread = QThread.currentThread()
        python_thread = threading.current_thread()

        self.progress.emit(f"QThread ID: {current_thread}", 1)
        self.progress.emit(f"Python线程ID: {python_thread.ident}", 2)

        # 验证是否在工作线程中
        is_worker_thread = current_thread != QThread.currentThread()
        self.progress.emit(f"在工作线程: {is_worker_thread}", 3)
```

**技巧2：信号追踪**
```python
class SignalTracker(QObject):
    def __init__(self):
        super().__init__()
        self._signal_count = 0

    def track_signal(self, signal_name: str):
        self._signal_count += 1
        print(f"信号 {signal_name} 发射 (第{self._signal_count}次)")

# 使用方式
class Worker(QObject):
    progress = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.tracker = SignalTracker()

    @pyqtSlot()
    def run_task(self):
        for i in range(10):
            self.tracker.track_signal(f"progress({i})")
            self.progress.emit(i)
```

**技巧3：异常堆栈追踪**
```python
import traceback
from PyQt5.QtCore import pyqtSignal

class DebugWorker(QObject):
    error = pyqtSignal(str, str)  # 错误信息 + 堆栈跟踪

    @pyqtSlot()
    def execute(self):
        try:
            # 可能出错的任务
            self._risky_operation()
        except Exception as e:
            # 获取完整的堆栈跟踪
            stack_trace = traceback.format_exc()
            self.error.emit(str(e), stack_trace)

    def _risky_operation(self):
        # 模拟可能出错的操作
        raise ValueError("这是一个示例错误")
```

#### 7.3 性能优化指南

**优化1：减少信号频率**
```python
# ❌ 频繁发射信号，可能影响性能
class InefficientWorker(QObject):
    progress = pyqtSignal(int)

    @pyqtSlot()
    def run_task(self):
        for i in range(100000):
            # 每次循环都发射信号，性能低下
            self.progress.emit(i)

# ✅ 优化后的代码
class EfficientWorker(QObject):
    progress = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self._last_progress = 0

    @pyqtSlot()
    def run_task(self):
        total = 100000
        for i in range(total):
            # 只在进度有显著变化时发射信号
            current_progress = int((i / total) * 100)
            if current_progress != self._last_progress:
                self.progress.emit(current_progress)
                self._last_progress = current_progress
```

**优化2：批量处理**
```python
# ❌ 单个处理，效率低下
class SlowWorker(QObject):
    result = pyqtSignal(object)

    @pyqtSlot()
    def process_items(self, items):
        for item in items:
            result = self.process_single_item(item)
            self.result.emit(result)

# ✅ 批量处理，提高效率
class FastWorker(QObject):
    result = pyqtSignal(list)

    @pyqtSlot()
    def process_items(self, items):
        batch_size = 100
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            results = []
            for item in batch:
                results.append(self.process_single_item(item))
            self.result.emit(results)
```

#### 7.4 内存管理最佳实践

**实践1：及时释放大对象**
```python
class MemoryAwareWorker(QObject):
    progress = pyqtSignal(int)

    @pyqtSlot(object)
    def process_large_data(self, large_data):
        try:
            # 处理数据块
            for i, chunk in enumerate(large_data):
                # 处理当前块
                result = self.process_chunk(chunk)

                # 立即释放引用
                del chunk

                # 报告进度
                progress = int((i + 1) / len(large_data) * 100)
                self.progress.emit(progress)

        finally:
            # 确保释放大对象引用
            del large_data

    def process_chunk(self, chunk):
        # 模拟数据处理
        return chunk.upper() if isinstance(chunk, str) else chunk
```

**实践2：避免循环引用**
```python
# ❌ 可能导致内存泄漏
class LeakyWorker(QObject):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window  # 创建循环引用

    @pyqtSlot()
    def execute(self):
        # 如果main_window持有worker的引用，会形成循环引用
        pass

# ✅ 避免循环引用的解决方案
class SafeWorker(QObject):
    def __init__(self, main_window):
        super().__init__()
        # 使用弱引用避免循环引用
        import weakref
        self._main_window_ref = weakref.ref(main_window)

    @pyqtSlot()
    def execute(self):
        main_window = self._main_window_ref()
        if main_window:
            # 安全地使用main_window
            pass
```

#### 7.5 单元测试策略

**测试线程安全组件**
```python
import unittest
from PyQt5.QtTest import QSignalSpy
from PyQt5.QtCore import QCoreApplication, QTimer

class TestWorker(unittest.TestCase):
    def setUp(self):
        # 创建Qt应用实例（如果还没有）
        if not QCoreApplication.instance():
            self.app = QCoreApplication([])
        else:
            self.app = QCoreApplication.instance()

    def test_worker_signals(self):
        """测试Worker的信号发射"""
        worker = SafeCounter()

        # 使用信号间谍捕获信号
        spy = QSignalSpy(worker.progress)

        # 启动任务
        worker.increment()

        # 等待信号发射
        QTimer.singleShot(100, self.app.quit)
        self.app.exec_()

        # 验证信号
        self.assertEqual(len(spy), 1)
        self.assertEqual(spy[0][0], 1)  # 第一个信号的值

    def test_thread_safety(self):
        """测试线程安全性"""
        # 实现并发测试逻辑
        pass

if __name__ == '__main__':
    unittest.main()
```

#### 7.6 常见错误代码分析

**错误1：跨线程UI操作**
```python
# ❌ 错误：在工作线程中操作UI
class BadWorker(QObject):
    def __init__(self, label):
        super().__init__()
        self.label = label  # UI控件引用

    @pyqtSlot()
    def run_task(self):
        # 危险：跨线程操作UI
        self.label.setText("正在处理...")  # 可能导致崩溃

# ✅ 正确解决方案
class GoodWorker(QObject):
    update_text = pyqtSignal(str)

    @pyqtSlot()
    def run_task(self):
        # 安全：通过信号更新UI
        self.update_text.emit("正在处理...")

# 在主窗口中连接信号
# worker.update_text.connect(self.label.setText)
```

**错误2：未处理的异常**
```python
# ❌ 错误：异常可能导致线程崩溃
class FragileWorker(QObject):
    @pyqtSlot()
    def run_task(self):
        # 如果这里抛出异常，线程会崩溃
        result = risky_operation()  # 没有异常处理

# ✅ 正确解决方案
class RobustWorker(QObject):
    error = pyqtSignal(str)

    @pyqtSlot()
    def run_task(self):
        try:
            result = risky_operation()
        except Exception as e:
            # 捕获异常并通过信号报告
            self.error.emit(f"任务失败: {str(e)}")
```

#### 7.7 故障排查清单

**遇到问题时，按以下步骤排查：**

1. **检查线程亲和性**
   - UI操作是否在主线程？
   - 工作是否在正确的线程中执行？

2. **验证信号槽连接**
   - 信号和槽是否正确连接？
   - 连接类型是否合适？

3. **检查资源管理**
   - 线程和工作对象是否正确清理？
   - 是否存在内存泄漏？

4. **分析并发问题**
   - 是否存在竞态条件？
   - 是否正确使用互斥锁？

5. **验证异常处理**
   - 所有可能的异常是否都被捕获？
   - 错误信息是否清晰有用？

6. **检查性能问题**
   - 信号发射频率是否过高？
   - 是否存在不必要的阻塞操作？

---

### 第8章：总结与最佳实践

恭喜您！通过以上深入的学习和问题排查，您已经掌握了构建健壮、响应迅速的PyQt应用程序的核心技术。请牢记以下最佳实践：

1.  **始终使用 `moveToThread`**: 这是使用QThread的现代标准，它能保证清晰的职责分离。
2.  **Worker必须继承 `QObject`**: 这是使用信号槽和 `moveToThread` 的前提。
3.  **UI操作严格限制在主线程**: 任何对UI控件的修改都必须在主线程的槽函数中进行。工作线程只能通过发射信号来“请求”UI更新。
4.  **安全地传递数据**: 启动时通过 `__init__` 传递参数，运行时通过信号槽传递数据。避免在线程间共享“裸”的可变变量。
5.  **做好错误处理**: 为您的Worker添加 `error` 信号，让程序在遇到问题时能优雅地失败，而不是崩溃。
6.  **管理好生命周期**: 确保`finished`信号正确连接到清理函数 (`quit`, `deleteLater`)，防止资源泄漏。

现在，您可以充满信心地在自己的项目中应用多线程技术，打造出专业级的桌面应用程序了。