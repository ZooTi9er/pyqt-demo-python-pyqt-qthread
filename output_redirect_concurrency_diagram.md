# `output_redirect.py` 并发模型图示

以下是 `output_redirect.py` 脚本中多进程和多线程并发模型的 Mermaid 图示。

```mermaid
graph TD
    subgraph "Main Process (GUI Thread)"
        A["QApplication"] --> B["QSplitter Window"]
        B --> C1["QTextEdit out_a"]
        B --> C2["QTextEdit out_b"]
        D["TextEditDispatcher QThread"]
        D -- "add_connection" --> C1
        D -- "add_connection" --> C2
        D -- "invokeMethod" --> C1
        D -- "invokeMethod" --> C2
    end

    subgraph "TextEditDispatcher Thread"
        E["TextEditDispatcher.run()"]
        E -- "poll & recv" --> F1["Pipe cna_recv"]
        E -- "poll & recv" --> F2["Pipe cnb_recv"]
        F1 -- "data" --> E
        F2 -- "data" --> E
    end

    subgraph "Child Process A"
        G1["Process A (Alice)"]
        G1 -- "sys.stdout redirect" --> H1["PipeOutput"]
        H1 -- "send data" --> I1["Pipe cna_send"]
    end

    subgraph "Child Process B"
        G2["Process B (Bob)"]
        G2 -- "sys.stdout redirect" --> H2["PipeOutput"]
        H2 -- "send data" --> I2["Pipe cnb_send"]
    end

    I1 -- "data" --> F1
    I2 -- "data" --> F2
    D -- "start" --> E
    A -- "app.exec_()" --> D
    A -- "start" --> G1
    A -- "start" --> G2
```

---

# 进程与线程的内存模型

```mermaid
graph TD
    subgraph "操作系统"
        OS_CPU["CPU 核心 1"]
        OS_CPU2["CPU 核心 2"]
    end

    subgraph "进程 A (独立内存空间)"
        A_MEM["内存空间 A"]
        A_THREAD1["线程 A1 (执行代码)"]
        A_THREAD2["线程 A2 (执行代码)"]
        A_THREAD1 -- "共享" --> A_MEM
        A_THREAD2 -- "共享" --> A_MEM
    end

    subgraph "进程 B (独立内存空间)"
        B_MEM["内存空间 B"]
        B_THREAD1["线程 B1 (执行代码)"]
        B_THREAD1 -- "共享" --> B_MEM
    end

    A_MEM -- "隔离" --> B_MEM
    OS_CPU -- "调度" --> A_THREAD1
    OS_CPU2 -- "调度" --> B_THREAD1
    A_THREAD1 -- "Python GIL" --> A_THREAD2
    A_THREAD2 -- "Python GIL" --> A_THREAD1