# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个 PyQt 多线程和多进程综合演示项目，展示了在 PyQt 应用程序中实现并发编程的不同方法。项目包含多个子项目和示例，涵盖了从基础的线程/进程使用到完整的应用程序架构，适用于各种场景的后台任务处理学习。

## 开发环境配置

### 环境要求
- Python 3.7+ (推荐 3.10+)
- PyQt5 或 PyQt6
- multiprocessing (标准库)
- uv (推荐) 或 pip (依赖管理)
- pytest (测试框架)
- mypy, flake8 (代码质量工具)

### 常用命令

#### 直接运行核心示例
```bash
# 多进程示例：将外部进程输出重定向到 GUI
python output_redirect.py

# 线程池示例：使用 QThreadPool 和 QRunnable
python pyqt5_threading.py

# 经典线程示例：使用 QThread 和 QObject Worker
python qthread_example.py
```

#### 运行子项目
```bash
# 完整的 PyQt6 MVP 架构项目
cd pyqt
source .venv/bin/activate  # 如果使用虚拟环境
python -m app.main

# MVVM 架构的数学计算器项目
cd pyqt_math
python main.py

# 线程编程学习项目
cd thread
python main.py

# 多进程编程学习项目
cd process
python my_multiprocess2.py
```

#### 测试和代码质量
```bash
# 在各个子项目目录下运行测试
cd pyqt && pytest tests/
cd thread && pytest .  # 如果有测试

# 代码格式检查
cd pyqt && flake8 app/
flake8 *.py  # 检查根目录下的Python文件

# 类型检查
cd pyqt && mypy app/
mypy *.py  # 检查根目录文件类型

# 使用 uv 管理依赖（推荐）
uv pip install -r pyqt/requirements.txt
uv pip install -r pyqt/pyproject.toml  # 通过pyproject.toml安装
```

## 项目架构

### 主要示例文件

#### 1. `output_redirect.py` - 多进程模型
- **并发模型**: `multiprocessing.Process`
- **通信方式**: `multiprocessing.Pipe` + `QMetaObject.invokeMethod`
- **适用场景**: CPU 密集型任务（如 YOLO 图像识别）
- **核心组件**:
  - `PipeOutput` 类：重定向 stdout 到管道
  - `TextEditDispatcher` 类：跨线程安全更新 GUI
  - `print_name` 函数：后台进程任务

#### 2. `pyqt5_threading.py` - 线程池模型
- **并发模型**: `QThreadPool` + `QRunnable`
- **通信方式**: `pyqtSignal`
- **适用场景**: I/O 密集型任务或短期计算任务
- **核心组件**:
  - `Signals` 类：定义信号
  - `Thread` 类：可运行任务
  - `App` 类：主窗口和线程池管理

#### 3. `qthread_example.py` - 经典线程模型
- **并发模型**: `QThread` + `QObject` Worker
- **通信方式**: `pyqtSignal` + `moveToThread`
- **适用场景**: 长期运行的后台任务，需要精细控制
- **核心组件**:
  - `Worker` 类：业务逻辑工作者
  - `MyApp` 类：主窗口和线程管理

### 子项目结构详情

#### `pyqt/` - MVP 架构演示项目
```
pyqt/
├── app/                    # 应用代码 (MVP架构)
│   ├── main.py            # 主入口，组合视图和控制器
│   ├── config/            # 配置层
│   ├── controllers/       # 控制器层（业务逻辑）
│   ├── views/             # 视图层（UI组件）
│   └── resources/         # 资源层
├── tests/                 # 测试代码
├── docs/                  # 项目文档
├── pyproject.toml         # 项目配置 (PyQt6)
└── requirements.txt       # 依赖列表
```

#### `pyqt_math/` - MVVM 架构数学计算器
```
pyqt_math/
├── main.py                # 主入口
├── service/               # 服务层
│   ├── basic_math_service.py
│   └── math_service.py
├── view_model/            # 视图模型层
│   └── calculator_vm.py
├── view/                  # 视图层
│   └── calculator_window.py
├── mymath.py              # 数学功能模块
└── logs/                  # 日志目录
```

#### `thread/` - 线程编程学习项目
包含丰富的线程学习示例和文档：
- 线程基础概念 (`thread1.py`, `thread2.py`)
- 线程同步和锁 (`thread3_lock.py`)
- 线程池 (`thread5_pool.py`)
- 竞态条件示例 (`Competition*.py`)
- 详细的学习文档 (`thread_guide.md`, `CLAUDE_thread.md`)

#### `process/` - 多进程编程学习项目
```
process/
├── multiprocess.py        # 基础多进程示例
├── my_multiprocess2.py    # 高级多进程示例
├── bfs.py                 # 广度优先搜索示例
├── large_scale_integration.py  # 大规模集成
└── my_queue.py            # 进程间通信队列
```

#### `pyqtgraph/` - 第三方科学计算库
包含 PyQtGraph 库的完整源码，用于科学计算和数据可视化。

### 项目整体架构特点

1. **渐进式学习路径**: 从简单的并发示例到完整的应用架构
2. **多种架构模式**: MVP, MVVM, 传统分层架构
3. **并发模型全覆盖**: 多进程、多线程、线程池、信号槽通信
4. **文档驱动**: 每个子项目都有详细的文档和说明

## 并发模式选择指南

### CPU 密集型任务（推荐：多进程）
- **示例**: YOLO 图像识别
- **原因**: 真正并行执行，不受 GIL 限制
- **文件**: `output_redirect.py`

### I/O 密集型任务（推荐：线程池）
- **示例**: 串口通信、网络请求
- **原因**: 资源开销小，易于管理
- **文件**: `pyqt5_threading.py`

### 长期后台任务（推荐：经典线程）
- **示例**: 数据处理、持续监控
- **原因**: 支持优雅停止，生命周期管理清晰
- **文件**: `qthread_example.py`

## 开发最佳实践

### 线程安全
- 使用 `QMetaObject.invokeMethod` 跨线程更新 UI
- 通过 `pyqtSignal` 和 `pyqtSlot` 进行线程间通信
- 避免在工作线程中直接操作 GUI 组件

### 资源管理
- 正确处理线程和进程的生命周期
- 使用 `deleteLater` 避免内存泄漏
- 在应用退出时清理所有后台任务

### 错误处理
- 在工作线程中捕获异常并通过信号传递
- 实现适当的错误恢复机制
- 记录详细的调试信息

## 性能优化建议

### 进程池 vs 线程池
- 进程池：适合 CPU 密集型，充分利用多核
- 线程池：适合 I/O 密集型，开销较小

### 信号槽优化
- 使用 `@pyqtSlot` 装饰器提高性能
- 避免在高频信号中进行复杂计算
- 合理使用 `Qt.QueuedConnection` 和 `Qt.DirectConnection`

### 内存管理
- 及时断开不需要的信号连接
- 使用弱引用避免循环引用
- 定期检查对象生命周期

## 调试和故障排除

### 常见问题
1. **GUI 阻塞**: 检查是否在主线程中执行耗时操作
2. **跨线程更新 UI**: 使用信号槽机制，避免直接调用
3. **内存泄漏**: 确保正确清理线程和进程对象
4. **进程间通信**: 检查管道是否正确建立和关闭

### 调试技巧
- 使用 `print` 语句跟踪执行流程
- 利用 PyQt 的调试输出
- 检查线程和进程的运行状态
- 监控内存使用情况

## 学习路径建议

### 初学者路径
1. **基础概念学习**: 从 `thread/` 目录开始，学习线程基础概念
2. **简单示例**: 运行根目录下的三个核心示例文件
3. **架构理解**: 学习 `pyqt_math/` 的 MVVM 架构
4. **完整项目**: 研究 `pyqt/` 的 MVP 架构项目

### 进阶开发者路径
1. **并发模式对比**: 深入理解三种并发模式的适用场景
2. **信号槽机制**: 学习 `pyqt/claude_development_signal_slot_guide.md`
3. **项目架构**: 研究不同架构模式的优劣
4. **性能优化**: 学习进程池 vs 线程池的选择策略

### 专业应用开发
1. **YOLO 集成**: 参考 `YOLO_PyQt_并发编程学习指南.md`
2. **大规模应用**: 学习 `process/large_scale_integration.py`
3. **生产环境部署**: 参考各项目的配置和最佳实践

## 扩展开发

### 添加新的并发示例
1. 创建新的 Python 文件
2. 选择合适的并发模型
3. 实现相应的通信机制
4. 添加到文档中

### 集成到现有项目
1. 根据任务类型选择合适的并发模式
2. 复用相应的信号槽通信代码
3. 适配项目的架构和编码规范
4. 添加相应的测试用例

## 相关文档

### 核心文档
- `pyqt_threading_docs.md` - 详细的多线程文档和对比分析
- `YOLO_PyQt_并发编程学习指南.md` - YOLO 与 PyQt 集成的完整指南

### 子项目文档
- `pyqt/docs/` - 完整的 PyQt6 项目文档
- `pyqt/claude_development_guide.md` - 开发指南和最佳实践
- `pyqt/claude_development_signal_slot_guide.md` - 信号槽专题指南
- `thread/CLAUDE_thread.md` - 线程编程专题文档
- `thread/thread_guide.md` - 线程学习指南

### 技术文档
- `process/python_multiprocess_labs.md` - 多进程编程实验
- `process/my_multiprocess2.md` - 高级多进程技术
- `pyqt_math/project_analysis.md` - MVVM 架构分析

## 技术栈总结

- **GUI 框架**: PyQt5/PyQt6
- **并发模型**: multiprocessing, QThread, QThreadPool, asyncio
- **通信机制**: Pipe, pyqtSignal/pyqtSlot, QMetaObject, Queue
- **架构模式**: MVP, MVVM, 分层架构
- **测试框架**: pytest
- **代码质量**: flake8, mypy
- **依赖管理**: uv, pip
- **文档工具**: Markdown, Mermaid 图表