# PyQt6 项目开发指南
## Claude Development Guide for PyQt6 Projects

> **文档版本**: 1.0  
> **更新日期**: 2025年1月  
> **适用项目**: PyQt6 演示应用  
> **目标读者**: 开发团队成员、技术架构师、项目管理者

---

## 📋 目录 (Table of Contents)

1. [项目概述](#1-项目概述)
2. [高层架构设计](#2-高层架构设计)
3. [开发环境配置](#3-开发环境配置)
4. [架构深度解析](#4-架构深度解析)
5. [开发工作流与规范](#5-开发工作流与规范)
6. [高级主题与扩展](#6-高级主题与扩展)
7. [部署与维护](#7-部署与维护)
8. [故障排除指南](#8-故障排除指南)
9. [快速参考](#9-快速参考)

---

## 1. 项目概述

### 1.1 项目定位

本项目是一个基于 **PyQt6** 的演示应用程序，旨在展示现代 Python GUI 开发的最佳实践。项目采用 **MVP (Model-View-Presenter)** 架构模式，实现了视图与业务逻辑的清晰分离，为团队提供了一个可扩展、可维护的 GUI 应用开发模板。

### 1.2 核心价值主张

- **🏗️ 架构优雅**: 清晰的分层设计，高内聚低耦合
- **📖 文档完善**: 双语文档，详细的开发指南
- **🧪 测试覆盖**: 完整的测试框架和用例
- **🔧 易于扩展**: 模块化设计，便于功能扩展
- **🚀 开箱即用**: 完整的开发环境配置

### 1.3 技术选型理由

| 技术 | 版本 | 选择理由 |
|------|------|----------|
| **Python** | 3.10+ | 现代语法特性、强类型支持、生态丰富 |
| **PyQt6** | 6.8.1+ | 成熟稳定的 GUI 框架、跨平台支持、文档完善 |
| **pytest** | 7.4.0 | 功能强大的测试框架、插件生态丰富 |
| **uv** | latest | 快速的 Python 包管理器、现代化工具链 |

### 1.4 项目特色功能

- **🎨 现代化 UI**: 响应式布局、样式表支持
- **🔗 信号槽机制**: 使用现代 PyQt6 语法
- **📁 文件操作**: 完整的文件对话框集成
- **⚡ 错误处理**: 健壮的异常处理机制
- **🌐 国际化**: 支持多语言界面
- **📦 打包就绪**: 支持 PyInstaller、cx_Freeze 打包

---

## 2. 高层架构设计

### 2.1 整体架构图

```mermaid
graph TB
    subgraph "应用层 Application Layer"
        A[app/main.py<br/>应用入口点]
    end
    
    subgraph "表现层 Presentation Layer"
        B[app/views/<br/>UI 组件]
        C[app/resources/<br/>静态资源]
    end
    
    subgraph "业务逻辑层 Business Logic Layer"
        D[app/controllers/<br/>控制器]
    end
    
    subgraph "配置层 Configuration Layer"
        E[app/config/<br/>配置管理]
    end
    
    subgraph "测试层 Testing Layer"
        F[tests/<br/>测试用例]
    end
    
    A --> B
    A --> D
    A --> E
    A --> C
    D --> B
    B --> C
    F --> B
    F --> D
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style D fill:#e8f5e8
    style E fill:#fff3e0
    style F fill:#fce4ec
    style C fill:#f1f8e9
```

### 2.2 MVP 架构模式详解

#### Model-View-Presenter (MVP) 模式

```mermaid
graph LR
    subgraph "View Layer"
        V[MainWindowUI<br/>视图组件]
        VS[pyqtSignal<br/>信号机制]
    end
    
    subgraph "Presenter Layer"
        P[MainController<br/>业务逻辑];
        PH[@pyqtSlot<br/>槽函数]
    end
    
    subgraph "Model Layer"
        M[数据模型<br/>业务数据]
    end
    
    VS --> P
    P --> PH
    PH --> V
    P --> M
    M --> P
    
    style V fill:#e3f2fd
    style P fill:#e8f5e8
    style M fill:#fff3e0
```

#### 各层职责说明

**🎨 View Layer (视图层)**
- **位置**: `app/views/main_window.py`
- **职责**: 
  - UI 组件的创建和布局
  - 用户交互事件的捕获
  - 数据的展示和更新
  - 自定义信号的发射
- **设计原则**: 
  - 不包含业务逻辑
  - 通过信号与控制器通信
  - 提供公共方法供控制器调用

**🧠 Presenter Layer (控制器层)**
- **位置**: `app/controllers/main_controller.py`
- **职责**:
  - 处理用户交互事件
  - 执行业务逻辑
  - 协调视图和模型
  - 数据验证和转换
- **设计原则**:
  - 继承自 `QObject`
  - 使用 `@pyqtSlot` 装饰器
  - 不直接操作 UI 组件细节

**📊 Model Layer (模型层)**
- **位置**: (当前项目中较简单，逻辑在控制器中)
- **职责**:
  - 数据的定义和管理
  - 业务规则的实现
  - 数据持久化
  - 状态管理

### 2.3 数据流架构

```mermaid
sequenceDiagram
    participant User as 用户
    participant View as 视图层
    participant Controller as 控制器层
    participant Config as 配置层
    
    User->>View: 用户操作 (点击/输入)
    View->>View: 触发内部事件
    View->>Controller: 发射 pyqtSignal
    Controller->>Controller: 执行业务逻辑
    Controller->>Config: 读取配置
    Config-->>Controller: 返回配置数据
    Controller->>View: 调用公共方法
    View->>User: 更新界面显示
```

### 2.4 模块依赖关系

```mermaid
graph TD
    A[main.py] --> B[views/main_window.py]
    A --> C[controllers/main_controller.py]
    A --> D[config/settings.py]
    A --> E[resources/resources.qrc]
    
    C --> B
    B --> F[PyQt6 Widgets]
    C --> G[PyQt6 Core]
    D --> H[typing 模块]
    
    I[tests/test_main_window.py] --> B
    I --> J[pytest]
    
    style A fill:#ffebee
    style B fill:#e8eaf6
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#f1f8e9
    style I fill:#fce4ec
```

---

## 3. 开发环境配置

### 3.1 系统要求

**📋 基础环境**
- **操作系统**: Windows 10+, macOS 10.15+, Ubuntu 20.04+
- **Python 版本**: 3.10 或更高版本
- **内存**: 最少 4GB RAM (推荐 8GB+)
- **存储**: 至少 2GB 可用空间

**🔧 开发工具推荐**
- **IDE**: PyCharm Professional / VS Code
- **Python 环境**: uv (推荐) / venv
- **版本控制**: Git 2.30+
- **包管理**: uv (现代化工具)

### 3.2 环境搭建详细步骤

#### 步骤 1: 安装 Python 环境

**Windows 系统**
```powershell
# 使用 winget 安装 Python
winget install Python.Python.3.11

# 或从 python.org 下载安装包
# https://www.python.org/downloads/
```

**macOS 系统**
```bash
# 使用 Homebrew 安装
brew install python@3.11

# 或使用 pyenv 管理多版本
brew install pyenv
pyenv install 3.11.7
pyenv global 3.11.7
```

**Linux 系统 (Ubuntu)**
```bash
# 使用 apt 安装
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-dev

# 或使用 deadsnakes PPA
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install python3.11
```

#### 步骤 2: 安装 uv 包管理器

```bash
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# 验证安装
uv --version
```

#### 步骤 3: 项目环境配置

```bash
# 进入项目目录
cd /path/to/pyqt_demo/pyqt

# 创建虚拟环境
uv venv .venv

# 激活虚拟环境
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 安装项目依赖
uv pip install -r requirements.txt

# 验证安装
python -c "import PyQt6; print('PyQt6 安装成功')"
```

### 3.3 IDE 配置指南

#### PyCharm Professional 配置

**1. 项目解释器设置**
```
File → Settings → Project: pyqt → Python Interpreter
选择: .venv/bin/python (或 .venv\Scripts\python.exe)
```

**2. 代码风格配置**
```
File → Settings → Editor → Code Style → Python
- 缩进: 4 空格
- 行长度: 119 字符
- 导入排序: 按类型分组
```

**3. 运行配置**
```
Run → Edit Configurations → +
Name: PyQt Demo
Script: app/main.py
Python interpreter: 项目解释器
Working directory: 项目根目录
```

#### VS Code 配置

**1. Python 扩展安装**
```bash
code --install-extension ms-python.python
code --install-extension ms-python.pylint
code --install-extension ms-python.black-formatter
```

**2. 工作区设置 (.vscode/settings.json)**
```json
{
    "python.defaultInterpreterPath": "./.venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "python.formatting.blackArgs": ["--line-length", "119"],
    "editor.lineLength": 119,
    "editor.insertSpaces": true,
    "editor.tabSize": 4,
    "files.associations": {
        "*.py": "python"
    }
}
```

**3. 调试配置 (.vscode/launch.json)**
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: PyQt App",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/app/main.py",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}",
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        }
    ]
}
```

### 3.4 开发工具集成

#### 代码质量工具

**安装代码检查工具**
```bash
# 类型检查
uv pip install mypy

# 代码格式化
uv pip install black isort

# 代码分析
uv pip install pylint flake8

# 测试覆盖率
uv pip install pytest-cov
```

**Pre-commit 配置 (.pre-commit-config.yaml)**
```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
  
  - repo: https://github.com/psf/black
    rev: 23.1.0
    hooks:
      - id: black
        language_version: python3
        args: [--line-length=119]
  
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: [--profile=black, --line-length=119]
```

**安装 pre-commit**
```bash
uv pip install pre-commit
pre-commit install
```

### 3.5 验证环境配置

#### 运行验证脚本

```bash
# 创建验证脚本 verify_environment.py
cat > verify_environment.py << 'EOF'
#!/usr/bin/env python3
"""环境验证脚本"""

import sys
import subprocess
from pathlib import Path

def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✅ Python 版本: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python 版本过低: {version.major}.{version.minor}.{version.micro}")
        return False

def check_package_installation():
    """检查依赖包安装"""
    packages = ['PyQt6', 'pytest']
    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package} 已安装")
        except ImportError:
            print(f"❌ {package} 未安装")
            return False
    return True

def check_project_structure():
    """检查项目结构"""
    required_paths = [
        'app/main.py',
        'app/views/main_window.py',
        'app/controllers/main_controller.py',
        'app/config/settings.py',
        'tests/test_main_window.py'
    ]
    
    for path in required_paths:
        if Path(path).exists():
            print(f"✅ {path} 存在")
        else:
            print(f"❌ {path} 不存在")
            return False
    return True

def main():
    """主验证函数"""
    print("🔍 开始环境验证...")
    print("-" * 40)
    
    checks = [
        check_python_version(),
        check_package_installation(),
        check_project_structure()
    ]
    
    print("-" * 40)
    if all(checks):
        print("🎉 环境验证通过，可以开始开发！")
        return 0
    else:
        print("❌ 环境验证失败，请检查配置")
        return 1

if __name__ == "__main__":
    sys.exit(main())
EOF

# 运行验证
python verify_environment.py
```

---

## 4. 架构深度解析

### 4.1 分层架构详细说明

#### 4.1.1 应用入口层 (Application Entry Layer)

**文件**: `app/main.py`

```python
class MainWindow(QMainWindow):
    """主窗口类 - 应用程序的顶层容器"""
    
    def __init__(self):
        super().__init__()
        # 1. 基础配置
        self.setup_window_properties()
        
        # 2. 创建视图组件
        self.main_ui = MainWindowUI()
        self.setCentralWidget(self.main_ui)
        
        # 3. 创建控制器
        self.controller = MainController(self.main_ui)
        
        # 4. 加载资源
        self.load_stylesheet()
        
    def setup_window_properties(self):
        """设置窗口属性"""
        self.setWindowTitle(WINDOW_TITLE)
        self.setGeometry(100, 100, *WINDOW_SIZE)
```

**设计原则**:
- **单一职责**: 仅负责应用的初始化和组件组合
- **依赖注入**: 将视图注入控制器，实现松耦合
- **配置驱动**: 从配置层获取窗口属性

#### 4.1.2 视图层 (View Layer)

**核心概念**:
- **被动视图 (Passive View)**: 视图不包含业务逻辑
- **信号驱动**: 通过 `pyqtSignal` 通知外部事件
- **公共接口**: 提供方法供控制器操作 UI

**信号槽设计模式**:

```python
class MainWindowUI(QWidget):
    """视图层实现示例"""
    
    # 自定义信号定义
    file_selected = pyqtSignal(str)          # 文件选择信号
    data_changed = pyqtSignal(dict)          # 数据变更信号
    validation_error = pyqtSignal(str)       # 验证错误信号
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.connect_internal_signals()
    
    def connect_internal_signals(self):
        """连接内部信号槽"""
        # 内部信号连接，避免在控制器中处理UI细节
        self.input_field.textChanged.connect(self.validate_input)
        self.submit_btn.clicked.connect(self.on_submit_click)
    
    @pyqtSlot()
    def on_submit_click(self):
        """处理提交按钮点击 - 转发给控制器"""
        # 这里不处理业务逻辑，只是转发信号
        text = self.input_field.text()
        if text:  # 基本的前端验证
            self.submit_clicked.emit(text)
    
    def display_result(self, message: str):
        """公共方法 - 供控制器调用"""
        self.output_area.append(message)
    
    def clear_form(self):
        """公共方法 - 清空表单"""
        self.input_field.clear()
        self.output_area.clear()
```

**视图层最佳实践**:
1. **最小化逻辑**: 只包含 UI 相关的逻辑
2. **信号标准化**: 定义清晰的信号接口
3. **状态管理**: 维护 UI 状态，不涉及业务状态
4. **可测试性**: 提供公共方法便于单元测试

#### 4.1.3 控制器层 (Controller Layer)

**设计模式**: Presenter Pattern

```python
class MainController(QObject):
    """控制器层实现示例"""
    
    def __init__(self, ui: MainWindowUI):
        super().__init__()
        self.ui = ui
        self.model = DataModel()  # 数据模型
        self.connect_signals()
        
    def connect_signals(self):
        """连接视图信号到控制器槽函数"""
        # 用户交互信号
        self.ui.submit_clicked.connect(self.handle_submit)
        self.ui.file_selected.connect(self.handle_file_selection)
        
        # 数据变更信号
        self.model.data_changed.connect(self.update_view)
    
    @pyqtSlot(str)
    def handle_submit(self, text: str):
        """处理提交请求"""
        try:
            # 1. 数据验证
            validated_data = self.validate_input(text)
            
            # 2. 业务逻辑处理
            result = self.model.process_data(validated_data)
            
            # 3. 更新视图
            self.ui.display_result(f"处理结果: {result}")
            
        except ValidationError as e:
            # 4. 错误处理
            self.ui.show_error(f"验证失败: {e}")
        except Exception as e:
            # 5. 异常处理
            self.ui.show_error(f"处理失败: {e}")
            logging.error(f"处理提交时发生错误: {e}", exc_info=True)
```

**控制器层最佳实践**:
1. **业务逻辑封装**: 所有业务逻辑都在控制器中
2. **异常处理**: 完善的错误处理和日志记录
3. **异步处理**: 耗时操作使用异步处理
4. **状态协调**: 协调视图和模型的状态同步

#### 4.1.4 配置层 (Configuration Layer)

**配置管理策略**:

```python
# app/config/settings.py
from typing import Final, List, Tuple, Dict, Any
from pathlib import Path

class Config:
    """配置管理类"""
    
    # 应用基础配置
    APP_NAME: Final[str] = "PyQt6 演示应用"
    APP_VERSION: Final[str] = "1.0.0"
    APP_AUTHOR: Final[str] = "开发团队"
    
    # 窗口配置
    WINDOW_TITLE: Final[str] = f"{APP_NAME} v{APP_VERSION}"
    WINDOW_SIZE: Final[Tuple[int, int]] = (1000, 700)
    WINDOW_MIN_SIZE: Final[Tuple[int, int]] = (800, 600)
    WINDOW_POSITION: Final[Tuple[int, int]] = (100, 100)
    
    # 样式配置
    THEME: Final[str] = "light"  # light, dark, auto
    STYLESHEET_PATH: Final[str] = ":/resources/styles/main_style.qss"
    FONT_FAMILY: Final[str] = "Microsoft YaHei UI"
    FONT_SIZE: Final[int] = 10
    
    # 文件配置
    SUPPORTED_FORMATS: Final[List[Tuple[str, str]]] = [
        ("文本文件", "*.txt"),
        ("Python 文件", "*.py"),
        ("JSON 文件", "*.json"),
        ("所有文件", "*")
    ]
    
    # 日志配置
    LOG_LEVEL: Final[str] = "INFO"
    LOG_FORMAT: Final[str] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: Final[Path] = Path("logs/app.log")
    
    # 性能配置
    MAX_FILE_SIZE: Final[int] = 10 * 1024 * 1024  # 10MB
    ASYNC_TIMEOUT: Final[int] = 30  # 30秒
    
    # 开发配置
    DEBUG_MODE: Final[bool] = True
    AUTO_RELOAD: Final[bool] = True
    
    @classmethod
    def get_window_config(cls) -> Dict[str, Any]:
        """获取窗口配置"""
        return {
            'title': cls.WINDOW_TITLE,
            'size': cls.WINDOW_SIZE,
            'min_size': cls.WINDOW_MIN_SIZE,
            'position': cls.WINDOW_POSITION
        }
    
    @classmethod
    def get_theme_config(cls) -> Dict[str, Any]:
        """获取主题配置"""
        return {
            'theme': cls.THEME,
            'stylesheet': cls.STYLESHEET_PATH,
            'font_family': cls.FONT_FAMILY,
            'font_size': cls.FONT_SIZE
        }
```

### 4.2 信号槽机制最佳实践

#### 4.2.1 现代 PyQt6 信号槽语法

**信号定义**:
```python
from PyQt6.QtCore import QObject, pyqtSignal

class DataProcessor(QObject):
    """数据处理器 - 信号定义示例"""
    
    # 基础信号
    started = pyqtSignal()
    finished = pyqtSignal()
    
    # 带参数信号
    progress_updated = pyqtSignal(int)  # 进度 (0-100)
    data_processed = pyqtSignal(dict)   # 处理结果
    error_occurred = pyqtSignal(str)    # 错误信息
    
    # 重载信号 (不同参数类型)
    value_changed = pyqtSignal(int, name='valueChangedInt')
    value_changed = pyqtSignal(float, name='valueChangedFloat')
    value_changed = pyqtSignal(str, name='valueChangedStr')
```

**槽函数定义**:
```python
from PyQt6.QtCore import pyqtSlot

class UIController(QObject):
    """UI 控制器 - 槽函数定义示例"""
    
    def __init__(self):
        super().__init__()
        self.processor = DataProcessor()
        self.connect_signals()
    
    def connect_signals(self):
        """连接信号槽 - 使用现代语法"""
        # 基础连接
        self.processor.started.connect(self.on_processing_started)
        self.processor.finished.connect(self.on_processing_finished)
        
        # 带参数连接
        self.processor.progress_updated.connect(self.update_progress_bar)
        self.processor.data_processed.connect(self.display_results)
        self.processor.error_occurred.connect(self.show_error)
        
        # 使用 lambda 进行参数转换
        button.clicked.connect(lambda: self.process_data('default'))
        
        # 使用 functools.partial 进行参数绑定
        from functools import partial
        button.clicked.connect(partial(self.process_data, source='button'))
    
    @pyqtSlot()
    def on_processing_started(self):
        """处理开始槽函数"""
        self.status_label.setText("处理中...")
        self.progress_bar.setValue(0)
        self.process_button.setEnabled(False)
    
    @pyqtSlot(int)
    def update_progress_bar(self, value: int):
        """更新进度条槽函数"""
        self.progress_bar.setValue(value)
        self.status_label.setText(f"处理中... {value}%")
    
    @pyqtSlot(dict)
    def display_results(self, results: dict):
        """显示结果槽函数"""
        self.results_text.setText(str(results))
        self.status_label.setText("处理完成")
        self.process_button.setEnabled(True)
    
    @pyqtSlot(str)
    def show_error(self, error_message: str):
        """显示错误槽函数"""
        self.status_label.setText(f"错误: {error_message}")
        self.process_button.setEnabled(True)
```

### 4.3 数据流和状态管理

#### 4.3.1 单向数据流架构

```mermaid
graph TD
    A[用户操作] --> B[View 发射信号]
    B --> C[Controller 处理]
    C --> D[Model 更新]
    D --> E[Model 发射变更信号]
    E --> F[Controller 接收]
    F --> G[View 更新显示]
    G --> H[用户看到结果]
    
    style A fill:#e3f2fd
    style B fill:#e8eaf6
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#fff3e0
    style F fill:#e8f5e8
    style G fill:#e8eaf6
    style H fill:#e3f2fd
```

#### 4.3.2 状态管理模式

**状态管理器实现**:
```python
from typing import Dict, Any, Callable
from PyQt6.QtCore import QObject, pyqtSignal

class StateManager(QObject):
    """状态管理器"""
    
    state_changed = pyqtSignal(str, object)  # state_name, new_value
    
    def __init__(self):
        super().__init__()
        self._state: Dict[str, Any] = {}
        self._watchers: Dict[str, List[Callable]] = {}
    
    def set_state(self, key: str, value: Any):
        """设置状态"""
        old_value = self._state.get(key)
        if old_value != value:
            self._state[key] = value
            self.state_changed.emit(key, value)
            
            # 通知观察者
            if key in self._watchers:
                for watcher in self._watchers[key]:
                    watcher(value, old_value)
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """获取状态"""
        return self._state.get(key, default)
    
    def watch_state(self, key: str, callback: Callable):
        """监听状态变化"""
        if key not in self._watchers:
            self._watchers[key] = []
        self._watchers[key].append(callback)

class AppState(StateManager):
    """应用状态管理"""
    
    def __init__(self):
        super().__init__()
        # 初始化默认状态
        self.set_state('user_logged_in', False)
        self.set_state('current_file', None)
        self.set_state('processing', False)
        self.set_state('theme', 'light')

# 在控制器中使用状态管理
class MainController(QObject):
    def __init__(self, ui: MainWindowUI):
        super().__init__()
        self.ui = ui
        self.state = AppState()
        self.setup_state_listeners()
    
    def setup_state_listeners(self):
        """设置状态监听器"""
        self.state.watch_state('processing', self.on_processing_state_changed)
        self.state.watch_state('theme', self.on_theme_changed)
    
    @pyqtSlot(bool, bool)
    def on_processing_state_changed(self, is_processing: bool, was_processing: bool):
        """处理状态变化"""
        self.ui.process_button.setEnabled(not is_processing)
        if is_processing:
            self.ui.status_label.setText("处理中...")
        else:
            self.ui.status_label.setText("就绪")
```

### 4.4 设计模式应用

#### 4.4.1 观察者模式 (Observer Pattern)

```python
from typing import List, Protocol
from abc import ABC, abstractmethod

class Observer(Protocol):
    """观察者协议"""
    def update(self, subject: 'Subject') -> None:
        ...

class Subject(ABC):
    """被观察者基类"""
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer) -> None:
        """添加观察者"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer) -> None:
        """移除观察者"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self) -> None:
        """通知所有观察者"""
        for observer in self._observers:
            observer.update(self)

class FileModel(Subject):
    """文件模型 - 被观察者"""
    
    def __init__(self):
        super().__init__()
        self._file_path: str = ""
        self._content: str = ""
        self._modified: bool = False
    
    @property
    def file_path(self) -> str:
        return self._file_path
    
    @file_path.setter
    def file_path(self, value: str):
        if self._file_path != value:
            self._file_path = value
            self._modified = True
            self.notify()
    
    def load_content(self, content: str):
        """加载内容"""
        if self._content != content:
            self._content = content
            self._modified = False
            self.notify()

class FileController(Observer):
    """文件控制器 - 观察者"""
    
    def __init__(self, model: FileModel, ui: MainWindowUI):
        self.model = model
        self.ui = ui
        self.model.attach(self)
    
    def update(self, subject: Subject) -> None:
        """接收模型更新通知"""
        if isinstance(subject, FileModel):
            self.ui.file_path_label.setText(subject.file_path)
            self.ui.content_area.setPlainText(subject._content)
            self.ui.save_button.setEnabled(subject._modified)
```

---

## 5. 开发工作流与规范

### 5.1 代码规范与最佳实践

#### 5.1.1 代码风格指南

**PEP8 兼容性**:
```python
# ✅ 正确的导入顺序
import os           # 标准库
import sys
from typing import Optional, Dict, List

from PyQt6.QtWidgets import QMainWindow, QWidget  # 第三方库
from PyQt6.QtCore import pyqtSignal, QObject

from app.config.settings import WINDOW_SIZE  # 本地导入
from app.views.main_window import MainWindowUI

# ✅ 正确的类定义
class MainController(QObject):
    """主窗口控制器类
    
    负责处理用户交互事件和业务逻辑，协调视图和模型。
    继承自 QObject 以支持信号槽机制。
    """
    
    def __init__(self, ui: MainWindowUI):
        super().__init__()
        self.ui = ui
        self._setup_connections()
    
    def _setup_connections(self) -> None:
        """设置信号槽连接
        
        Returns:
            None
        """
        self.ui.submit_btn.clicked.connect(self._handle_submit)
```

**命名规范**:
```python
# 类名：大驼峰命名法 (PascalCase)
class MainWindowController:
    pass

class DataProcessor:
    pass

# 函数和变量：小写下划线命名法 (snake_case)
def process_user_input(input_text: str) -> Optional[str]:
    user_data = validate_input(input_text)
    return user_data

# 常量：大写下划线命名法 (UPPER_SNAKE_CASE)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
DEFAULT_THEME = "light"
WINDOW_MIN_WIDTH = 800

# 私有方法和属性：前缀下划线
class DataModel:
    def __init__(self):
        self._data: Dict[str, Any] = {}
        self._is_modified = False
    
    def _validate_data(self) -> bool:
        """私有验证方法"""
        return len(self._data) > 0
```

#### 5.1.2 类型提示规范

**函数类型注解**:
```python
from typing import (
    Optional, Union, List, Dict, Tuple,
    Callable, Protocol, TypeVar, Generic
)
from PyQt6.QtWidgets import QWidget, QPushButton
from PyQt6.QtCore import QObject, pyqtSignal

# 基础类型注解
def process_text(text: str) -> str:
    """处理文本
    
    Args:
        text: 输入文本
        
    Returns:
        str: 处理后的文本
    """
    return text.strip()

# 可选类型注解
def get_file_content(path: str) -> Optional[str]:
    """获取文件内容
    
    Args:
        path: 文件路径
        
    Returns:
        Optional[str]: 文件内容，失败时返回 None
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return None

# 复杂类型注解
def process_batch_data(
    data_list: List[Dict[str, Union[str, int, float]]]
) -> Tuple[bool, List[Dict[str, Any]]]:
    """批量数据处理
    
    Args:
        data_list: 数据列表
        
    Returns:
        Tuple[bool, List[Dict[str, Any]]]: (成功状态, 处理结果)
    """
    # 实现逻辑...
    pass

# 泛型类型注解
T = TypeVar('T')

class DataProcessor(Generic[T]):
    """通用数据处理器"""
    
    def __init__(self, data_type: type[T]):
        self.data_type = data_type
    
    def process(self, data: T) -> T:
        """处理数据"""
        return data
```

#### 5.1.3 文档字符串规范

**Google Style 文档字符串**:
```python
class FileProcessor:
    """文件处理器类
    
    负责处理文件的读取、写入和验证操作。支持多种文件格式，
    包括文本文件、JSON 文件和 CSV 文件。
    
    Attributes:
        file_path (str): 当前处理的文件路径
        encoding (str): 文件编码格式
        max_size (int): 最大文件大小限制
    
    Example:
        >>> processor = FileProcessor(encoding='utf-8', max_size=1024*1024)
        >>> content = processor.read_file('data.txt')
        >>> print(content)
        '文件内容'
    """
    
    def __init__(self, encoding: str = 'utf-8', max_size: int = 10*1024*1024):
        """初始化文件处理器
        
        Args:
            encoding: 文件编码格式，默认为 'utf-8'
            max_size: 最大文件大小（字节），默认为 10MB
        """
        self.file_path: Optional[str] = None
        self.encoding = encoding
        self.max_size = max_size
    
    def read_file(self, file_path: str) -> Optional[str]:
        """读取文件内容
        
        读取指定路径的文件内容，并进行基本的验证。
        如果文件不存在或读取失败，返回 None。
        
        Args:
            file_path: 文件路径
            
        Returns:
            Optional[str]: 文件内容，失败时返回 None
            
        Raises:
            FileNotFoundError: 文件不存在
            PermissionError: 没有读取权限
            UnicodeDecodeError: 文件编码错误
            
        Example:
            >>> processor = FileProcessor()
            >>> content = processor.read_file('example.txt')
            >>> if content:
            ...     print(f"文件长度: {len(content)}")
        """
        try:
            self.file_path = file_path
            
            # 检查文件大小
            file_size = os.path.getsize(file_path)
            if file_size > self.max_size:
                raise ValueError(f"文件过大: {file_size} > {self.max_size}")
            
            # 读取文件
            with open(file_path, 'r', encoding=self.encoding) as f:
                return f.read()
                
        except FileNotFoundError:
            logging.error(f"文件不存在: {file_path}")
            return None
        except PermissionError:
            logging.error(f"没有权限读取文件: {file_path}")
            return None
        except UnicodeDecodeError as e:
            logging.error(f"文件编码错误: {file_path}, {e}")
            return None
```

### 5.2 测试策略与用例编写

#### 5.2.1 测试架构设计

**测试分层结构**:
```
tests/
├── unit/                   # 单元测试
│   ├── test_controllers/
│   ├── test_views/
│   └── test_models/
├── integration/            # 集成测试
│   ├── test_ui_integration/
│   └── test_data_flow/
├── e2e/                    # 端到端测试
│   └── test_user_scenarios/
├── fixtures/               # 测试数据
│   ├── sample_files/
│   └── test_data.json
└── conftest.py            # pytest 配置
```

#### 5.2.2 单元测试最佳实践

**视图层测试**:
```python
# tests/unit/test_views/test_main_window.py
import pytest
from unittest.mock import Mock, patch
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest

from app.views.main_window import MainWindowUI

@pytest.fixture
def app(qtbot):
    """PyQt 应用 fixture"""
    test_app = QApplication.instance()
    if test_app is None:
        test_app = QApplication([])
    yield test_app
    test_app.quit()

@pytest.fixture
def main_window(app):
    """主窗口 fixture"""
    window = MainWindowUI()
    return window

class TestMainWindowUI:
    """主窗口UI测试类"""
    
    def test_window_initialization(self, main_window):
        """测试窗口初始化"""
        assert main_window.windowTitle() == "PyQt6 演示应用"
        assert main_window.layout() is not None
        assert main_window.input_field is not None
        assert main_window.output_area is not None
        assert main_window.submit_btn is not None
    
    def test_ui_components_properties(self, main_window):
        """测试UI组件属性"""
        # 测试输入框
        assert main_window.input_field.placeholderText() == "请输入内容..."
        assert not main_window.input_field.isReadOnly()
        
        # 测试输出区域
        assert main_window.output_area.isReadOnly()
        
        # 测试按钮
        assert main_window.submit_btn.isEnabled()
        assert main_window.clear_btn.isEnabled()
        assert main_window.file_btn.isEnabled()
    
    def test_input_field_interaction(self, main_window, qtbot):
        """测试输入框交互"""
        # 模拟用户输入
        test_text = "测试输入内容"
        qtbot.keyClicks(main_window.input_field, test_text)
        
        # 验证输入内容
        assert main_window.input_field.text() == test_text
    
    def test_button_click_events(self, main_window, qtbot):
        """测试按钮点击事件"""
        # 监听信号
        with qtbot.waitSignal(main_window.submit_btn.clicked, timeout=1000):
            qtbot.mouseClick(main_window.submit_btn, Qt.MouseButton.LeftButton)
        
        with qtbot.waitSignal(main_window.clear_btn.clicked, timeout=1000):
            qtbot.mouseClick(main_window.clear_btn, Qt.MouseButton.LeftButton)
    
    def test_file_selection_dialog(self, main_window, qtbot):
        """测试文件选择对话框"""
        # 模拟文件选择
        with patch('app.views.main_window.QFileDialog.getOpenFileName') \
             as mock_dialog:
            mock_dialog.return_value = ('/path/to/test.txt', '')
            
            with qtbot.waitSignal(main_window.file_selected, timeout=1000):
                qtbot.mouseClick(main_window.file_btn, Qt.MouseButton.LeftButton)
            
            # 验证对话框被调用
            mock_dialog.assert_called_once()
```

**控制器层测试**:
```python
# tests/unit/test_controllers/test_main_controller.py
import pytest
from unittest.mock import Mock, patch, MagicMock
from PyQt6.QtCore import QObject

from app.controllers.main_controller import MainController
from app.views.main_window import MainWindowUI

@pytest.fixture
def mock_ui():
    """模拟UI对象"""
    ui = Mock(spec=MainWindowUI)
    ui.input_field = Mock()
    ui.output_area = Mock()
    ui.submit_btn = Mock()
    ui.clear_btn = Mock()
    ui.file_btn = Mock()
    return ui

@pytest.fixture
def controller(mock_ui):
    """控制器fixture"""
    ctrl = MainController(mock_ui)
    return ctrl

class TestMainController:
    """主控制器测试类"""
    
    def test_controller_initialization(self, mock_ui):
        """测试控制器初始化"""
        controller = MainController(mock_ui)
        assert controller.ui == mock_ui
        
        # 验证信号槽连接
        mock_ui.submit_btn.clicked.connect.assert_called()
        mock_ui.clear_btn.clicked.connect.assert_called()
        mock_ui.file_btn.clicked.connect.assert_called()
    
    def test_handle_submit_with_valid_input(self, controller, mock_ui):
        """测试处理有效输入"""
        # 设置模拟输入
        test_input = "有效的测试内容"
        mock_ui.input_field.text.return_value = test_input
        
        # 执行测试
        controller.handle_submit()
        
        # 验证行为
        mock_ui.output_area.append.assert_called_with(f"输入内容: {test_input}")
        mock_ui.input_field.clear.assert_called_once()
    
    def test_handle_submit_with_empty_input(self, controller, mock_ui):
        """测试处理空输入"""
        # 设置空输入
        mock_ui.input_field.text.return_value = ""
        
        # 执行测试
        controller.handle_submit()
        
        # 验证错误消息
        mock_ui.output_area.append.assert_called_with("错误: 输入内容为空")
        mock_ui.input_field.clear.assert_called_once()
```

### 5.3 版本控制工作流

#### 5.3.1 Git 工作流规范

**分支策略 (Git Flow)**:
```mermaid
gitgraph
    commit id: "初始提交"
    branch develop
    checkout develop
    commit id: "开发基础"
    
    branch feature/user-input
    checkout feature/user-input
    commit id: "实现输入功能"
    commit id: "添加输入验证"
    
    checkout develop
    merge feature/user-input
    commit id: "合并输入功能"
    
    branch feature/file-dialog
    checkout feature/file-dialog
    commit id: "实现文件对话框"
    
    checkout develop
    merge feature/file-dialog
    commit id: "合并文件功能"
    
    checkout main
    merge develop tag: "v1.0.0"
    commit id: "发布版本"
```

**分支命名规范**:
```bash
# 主分支
main          # 主发布分支
develop       # 开发分支

# 功能分支
feature/功能名称          # 新功能开发
feature/user-authentication
feature/data-export

# 修复分支
bugfix/问题描述           # Bug 修复
bugfix/memory-leak
bugfix/ui-freeze

# 发布分支
release/版本号           # 发布准备
release/v1.1.0

# 热修复分支
hotfix/紧急修复           # 生产环境紧急修复
hotfix/critical-security-fix
```

#### 5.3.2 提交信息规范

**Conventional Commits 规范**:
```bash
# 提交格式
<类型>[可选的作用域]: <描述>

[可选的正文]

[可选的脚注]

# 提交类型
feat:     新功能
fix:      Bug 修复
docs:     文档更新
style:    代码格式化（不影响功能）
refactor: 重构（既不是新功能也不是修复）
test:     添加或修改测试
chore:    构建过程或辅助工具的变动
perf:     性能优化
ci:       CI配置文件和脚本的变动

# 示例
feat(ui): 添加用户输入验证功能
- 实现输入长度检查
- 添加字符类型验证
- 显示友好的错误消息

fix(controller): 修复文件读取时的编码错误
当文件包含非UTF-8字符时，应用会崩溃。
现在会尝试多种编码格式。

Closes #123

docs(readme): 更新安装说明
添加 Python 3.11 兼容性说明

refactor(auth): 重构用户认证逻辑
将认证逻辑从控制器中提取到独立的服务类

test(ui): 添加窗口组件的单元测试
覆盖所有主要的UI交互场景

style: 应用 Black 代码格式化

perf: 优化大数据文件的读取性能
使用流式读取减少内存占用
```

### 5.4 持续集成流水线

#### 5.4.1 GitHub Actions 配置

**CI/CD 工作流 (.github/workflows/ci.yml)**:
```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python-version: ['3.10', '3.11', '3.12']
        exclude:
          # 排除一些组合以节省资源
          - os: macos-latest
            python-version: '3.10'

    steps:
    - uses: actions/checkout@v4
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install uv
      run: |
        curl -LsSf https://astral.sh/uv/install.sh | sh
        echo "$HOME/.cargo/bin" >> $GITHUB_PATH
    
    - name: Set up virtual environment
      run: |
        uv venv .venv
        source .venv/bin/activate  # Linux/macOS
        # .venv\Scripts\activate  # Windows
    
    - name: Install dependencies
      run: |
        uv pip install -r requirements.txt
        uv pip install pytest pytest-cov pytest-qt black flake8 mypy
    
    - name: Code quality checks
      run: |
        # 代码格式检查
        black --check --line-length=119 app/
        
        # 代码风格检查
        flake8 app/ --max-line-length=119
        
        # 类型检查
        mypy app/ --ignore-missing-imports
    
    - name: Run tests
      run: |
        pytest tests/ -v --cov=app --cov-report=xml --cov-report=html
    
    - name: Upload coverage reports
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        flags: unittests
        name: codecov-umbrella
        fail_ci_if_error: false
```

---

## 6. 高级主题与扩展

### 6.1 性能优化技巧

#### 6.1.1 UI 性能优化

**延迟加载和虚拟化**:
```python
from PyQt6.QtWidgets import QListWidget, QListWidgetItem
from PyQt6.QtCore import QTimer, pyqtSignal

class VirtualizedListWidget(QListWidget):
    """虚拟化列表组件 - 处理大量数据"""
    
    def __init__(self):
        super().__init__()
        self._data = []
        self._visible_items = 50  # 可见项目数量
        self._load_threshold = 10  # 加载阈值
        
        # 连接滚动事件
        self.verticalScrollBar().valueChanged.connect(self._on_scroll)
    
    def set_data(self, data: list):
        """设置数据"""
        self._data = data
        self.clear()
        self._load_initial_items()
    
    def _load_initial_items(self):
        """加载初始项目"""
        count = min(len(self._data), self._visible_items)
        for i in range(count):
            item = QListWidgetItem(self._data[i])
            self.addItem(item)
    
    def _on_scroll(self, value: int):
        """滚动事件处理"""
        max_value = self.verticalScrollBar().maximum()
        
        # 接近底部时加载更多
        if max_value - value < self._load_threshold:
            self._load_more_items()
    
    def _load_more_items(self):
        """加载更多项目"""
        current_count = self.count()
        remaining = len(self._data) - current_count
        
        if remaining > 0:
            load_count = min(remaining, 20)  # 每次加载20个
            for i in range(load_count):
                index = current_count + i
                item = QListWidgetItem(self._data[index])
                self.addItem(item)
```

### 6.2 国际化支持

#### 6.2.1 多语言框架实现

**国际化管理器**:
```python
from typing import Dict, Optional
import json
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSignal

class I18nManager(QObject):
    """国际化管理器"""
    
    language_changed = pyqtSignal(str)  # 语言变更信号
    
    def __init__(self):
        super().__init__()
        self._translations: Dict[str, Dict[str, str]] = {}
        self._current_language = 'zh_CN'
        self._fallback_language = 'en_US'
        self._load_translations()
    
    def _load_translations(self):
        """加载翻译文件"""
        translations_dir = Path('app/resources/translations')
        
        for lang_file in translations_dir.glob('*.json'):
            lang_code = lang_file.stem
            try:
                with open(lang_file, 'r', encoding='utf-8') as f:
                    self._translations[lang_code] = json.load(f)
            except Exception as e:
                print(f"加载翻译文件失败 {lang_file}: {e}")
    
    def set_language(self, language_code: str):
        """设置当前语言"""
        if language_code in self._translations:
            self._current_language = language_code
            self.language_changed.emit(language_code)
        else:
            print(f"不支持的语言: {language_code}")
    
    def get_text(self, key: str, **kwargs) -> str:
        """获取翻译文本"""
        # 尝试当前语言
        text = self._get_text_from_language(key, self._current_language)
        
        # 如果未找到，尝试备用语言
        if text is None:
            text = self._get_text_from_language(key, self._fallback_language)
        
        # 如果仍未找到，返回键名
        if text is None:
            text = key
        
        # 格式化文本
        if kwargs:
            try:
                text = text.format(**kwargs)
            except (KeyError, ValueError) as e:
                print(f"文本格式化失败: {e}")
        
        return text
    
    def _get_text_from_language(self, key: str, language: str) -> Optional[str]:
        """从指定语言获取文本"""
        if language not in self._translations:
            return None
        
        # 支持嵌套键，如 'menu.file.open'
        keys = key.split('.')
        current = self._translations[language]
        
        try:
            for k in keys:
                current = current[k]
            return current
        except (KeyError, TypeError):
            return None
    
    def get_available_languages(self) -> Dict[str, str]:
        """获取可用语言列表"""
        return {
            'zh_CN': '简体中文',
            'en_US': 'English',
            'ja_JP': '日本語'
        }

# 全局国际化管理器实例
_i18n_manager = I18nManager()

def tr(key: str, **kwargs) -> str:
    """全局翻译函数"""
    return _i18n_manager.get_text(key, **kwargs)

def get_i18n_manager() -> I18nManager:
    """获取国际化管理器实例"""
    return _i18n_manager
```

### 6.3 插件架构设计

#### 6.3.1 插件系统基础框架

**插件接口定义**:
```python
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QObject, pyqtSignal

class PluginInterface(ABC):
    """插件接口"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """插件名称"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """插件版本"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """插件描述"""
        pass
    
    @abstractmethod
    def initialize(self, host_app: 'HostApplication') -> bool:
        """初始化插件
        
        Args:
            host_app: 主应用实例
            
        Returns:
            bool: 初始化是否成功
        """
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """清理插件资源"""
        pass
    
    @abstractmethod
    def get_widget(self) -> Optional[QWidget]:
        """获取插件UI组件
        
        Returns:
            Optional[QWidget]: 插件的UI组件，如果没有则返回None
        """
        pass
```

---

## 7. 部署与维护

### 7.1 打包配置

#### 7.1.1 PyInstaller 配置

**PyInstaller 规格文件 (pyqt_demo.spec)**:
```python
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['app/main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('app/resources', 'app/resources'),
        ('config', 'config'),
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtWidgets',
        'PyQt6.QtGui',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PyQt6Demo',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
```

### 7.2 监控和日志管理

#### 7.2.1 日志系统实现

**高级日志管理器**:
```python
import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Dict
from PyQt6.QtCore import QObject, pyqtSignal

class LogManager(QObject):
    """日志管理器"""
    
    log_message = pyqtSignal(str, str, str)  # level, message, module
    
    def __init__(self, app_name: str = "PyQt6Demo"):
        super().__init__()
        self.app_name = app_name
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志系统"""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # 文件处理器
        file_handler = logging.handlers.RotatingFileHandler(
            log_dir / f"{self.app_name}.log",
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
```

---

## 8. 故障排除指南

### 8.1 常见问题解决

#### 8.1.1 启动问题

**问题 1: ImportError: No module named 'PyQt6'**
```bash
# 解决方案
pip install PyQt6
# 或使用 uv
uv pip install PyQt6
```

**问题 2: 应用启动后立即退出**
```python
# 在 main.py 中添加调试信息
def main():
    try:
        print("正在创建 QApplication...")
        app = QApplication(sys.argv)
        
        print("正在创建主窗口...")
        window = MainWindow()
        
        print("正在显示窗口...")
        window.show()
        
        print("进入事件循环...")
        sys.exit(app.exec())
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
```

### 8.2 性能问题诊断

#### 8.2.1 内存泄漏检测

```python
import gc
import psutil
import os
from typing import Dict

class MemoryMonitor:
    """内存监控器"""
    
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.baseline_memory = self.get_memory_usage()
    
    def get_memory_usage(self) -> float:
        """获取当前内存使用量 (MB)"""
        return self.process.memory_info().rss / 1024 / 1024
    
    def check_memory_leak(self, threshold: float = 50.0) -> bool:
        """检查内存泄漏
        
        Args:
            threshold: 内存增长阈值 (MB)
            
        Returns:
            bool: 是否存在内存泄漏
        """
        current_memory = self.get_memory_usage()
        memory_increase = current_memory - self.baseline_memory
        
        print(f"基线内存: {self.baseline_memory:.1f}MB")
        print(f"当前内存: {current_memory:.1f}MB")
        print(f"内存增长: {memory_increase:.1f}MB")
        
        return memory_increase > threshold
```

---

## 9. 快速参考

### 9.1 常用命令速查

#### 9.1.1 开发命令

```bash
# 环境设置
uv venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# 安装依赖
uv pip install -r requirements.txt

# 运行应用
python -m app.main
python app/main.py

# 运行测试
pytest tests/ -v
pytest --cov=app tests/

# 代码质量检查
black --check app/
flake8 app/
mypy app/
```

#### 9.1.2 打包命令

```bash
# PyInstaller 打包
pyinstaller --clean --noconfirm pyqt_demo.spec

# 或者使用构建脚本
python scripts/build.py
```

### 9.2 代码模板

#### 9.2.1 控制器模板

```python
from typing import Optional
from PyQt6.QtCore import QObject, pyqtSlot
from app.views.example_view import ExampleView

class ExampleController(QObject):
    """示例控制器模板"""
    
    def __init__(self, view: ExampleView):
        super().__init__()
        self.view = view
        self.connect_signals()
    
    def connect_signals(self):
        """连接信号槽"""
        self.view.submit_btn.clicked.connect(self.handle_submit)
    
    @pyqtSlot()
    def handle_submit(self):
        """处理提交"""
        # 实现业务逻辑
        pass
```

#### 9.2.2 视图模板

```python
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PyQt6.QtCore import pyqtSignal

class ExampleView(QWidget):
    """示例视图模板"""
    
    # 自定义信号
    data_submitted = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        
        self.submit_btn = QPushButton("提交")
        layout.addWidget(self.submit_btn)
        
        self.setLayout(layout)
```

### 9.3 配置参考

#### 9.3.1 项目配置 (pyproject.toml)

```toml
[project]
name = "pyqt-demo"
version = "1.0.0"
description = "PyQt6 演示应用"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "PyQt6>=6.8.1",
    "pytest>=7.4.0",
]

[project.optional-dependencies]
dev = [
    "black>=23.0.0",
    "flake8>=6.0.0",
    "mypy>=1.0.0",
    "pytest-cov>=4.0.0",
]

[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta"
```

### 9.4 有用的链接和资源

#### 9.4.1 官方文档
- [PyQt6 官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [Python 官方文档](https://docs.python.org/3/)
- [pytest 文档](https://docs.pytest.org/)

#### 9.4.2 社区资源
- [PyQt6 示例代码](https://github.com/pyqt/examples)
- [Python GUI 开发最佳实践](https://realpython.com/python-gui-pyqt/)
- [Qt for Python](https://doc.qt.io/qtforpython/)

## 📚 附录

### A. 术语表

| 中文术语 | 英文术语 | 说明 |
|---------|---------|------|
| 信号槽 | Signal-Slot | Qt 的事件通信机制 |
| 控制器 | Controller | MVP 模式中的业务逻辑层 |
| 视图 | View | MVP 模式中的UI展示层 |
| 组件 | Widget | GUI 界面的基本元素 |
| 布局 | Layout | 管理UI组件排列方式的工具 |
| 资源文件 | Resource File | 存放图标、样式等静态资源的文件 |
| 国际化 | Internationalization (i18n) | 支持多语言的软件开发过程 |

### B. 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| 1.0.0 | 2025-01-16 | 初始版本，包含完整的开发指南 |

---

**🎉 恭喜！您已经完成了 PyQt6 项目开发指南的学习。**

这份指南涵盖了从项目初始化到部署维护的完整开发流程，希望能帮助您和您的团队高效地开发 PyQt6 应用程序。

如有任何问题或建议，欢迎反馈和贡献！