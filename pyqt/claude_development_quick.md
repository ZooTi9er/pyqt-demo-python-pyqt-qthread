# PyQt6 快速开发指南
## Quick Development Guide

> **版本**: 1.0  
> **目标**: 15-30 分钟快速上手 PyQt6 开发  
> **适用**: 新手入门、快速回顾、架构理解

---

## 📋 目录

1. [项目架构](#1-项目架构)
2. [信号槽机制](#2-信号槽机制)
3. [常用 PyQt 空间](#3-常用-pyqt-空间)
4. [快速开始](#4-快速开始)

---

## 1. 项目架构

### 1.1 整体架构图

我们的项目采用 **MVP (Model-View-Presenter)** 架构模式：

```mermaid
graph TB
    subgraph "应用层"
        A[main.py<br/>应用入口]
    end
    
    subgraph "视图层 View"
        B[MainWindowUI<br/>UI 组件]
        C[resources/<br/>样式表]
    end
    
    subgraph "控制器层 Presenter"
        D[MainController<br/>业务逻辑]
    end
    
    subgraph "配置层"
        E[settings.py<br/>配置管理]
    end
    
    A --> B
    A --> D
    A --> E
    A --> C
    D --> B
    B -.-> C
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style D fill:#e8f5e8
    style E fill:#fff3e0
    style C fill:#f1f8e9
```

### 1.2 数据流和信号槽通信

```mermaid
sequenceDiagram
    participant User as 用户
    participant View as 视图层
    participant Controller as 控制器层
    participant Config as 配置层
    
    User->>View: 点击按钮/输入文本
    View->>View: 触发内部事件
    View->>Controller: 发射 pyqtSignal
    Controller->>Controller: 执行业务逻辑
    Controller->>Config: 读取配置
    Config-->>Controller: 返回配置数据
    Controller->>View: 调用公共方法
    View->>User: 更新界面显示
```

### 1.3 文件结构

```
pyqt/
├── app/
│   ├── main.py              # 🎯 应用入口点
│   ├── config/
│   │   └── settings.py      # ⚙️ 配置管理
│   ├── controllers/
│   │   └── main_controller.py  # 🧠 业务逻辑控制器
│   ├── views/
│   │   └── main_window.py   # 🎨 UI 组件
│   └── resources/
│       ├── resources.qrc    # 📦 Qt 资源文件
│       └── styles/          # 🎨 样式表
└── claude_development_quick.md  # 📖 本文档
```

### 1.4 架构模式详解

**🎨 View Layer (视图层)**
- **文件**: `app/views/main_window.py`
- **职责**: UI 组件创建、用户交互捕获、信号发射
- **特点**: 不包含业务逻辑，通过信号与控制器通信

**🧠 Controller Layer (控制器层)**
- **文件**: `app/controllers/main_controller.py`
- **职责**: 业务逻辑处理、信号槽连接、视图更新
- **特点**: 继承 `QObject`，使用 `@pyqtSlot` 装饰器

**⚙️ Configuration Layer (配置层)**
- **文件**: `app/config/settings.py`
- **职责**: 应用常量、窗口配置、样式表路径
- **特点**: 集中化管理，易于维护

---

## 2. 信号槽机制

### 2.1 基础概念

**信号槽 (Signal-Slot)** 是 Qt 框架的核心事件通信机制：

- **信号 (Signal)**: 事件发生时发出的通知
- **槽 (Slot)**: 响应信号的函数或方法
- **连接**: 将信号与槽关联起来

### 2.2 项目中的信号槽使用

#### 🎯 自定义信号定义 (视图层)

```python
from PyQt6.QtCore import pyqtSignal

class MainWindowUI(QWidget):
    # 自定义信号
    file_selected = pyqtSignal(str)  # 文件选择信号
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.connect_internal_signals()
    
    def connect_internal_signals(self):
        # 连接内部信号槽
        self.submit_btn.clicked.connect(self.on_submit)
        self.clear_btn.clicked.connect(self.on_clear)
        self.file_btn.clicked.connect(self.on_file_select)
    
    def on_file_select(self):
        """处理文件选择"""
        file_path = self.get_file_path()
        if file_path:
            # 发射自定义信号
            self.file_selected.emit(file_path)
```

#### 🧠 信号槽连接 (控制器层)

```python
from PyQt6.QtCore import QObject, pyqtSlot

class MainController(QObject):
    def __init__(self, ui: MainWindowUI):
        super().__init__()
        self.ui = ui
        self.connect_signals()
    
    def connect_signals(self):
        """连接视图信号到控制器槽函数"""
        # 连接按钮点击事件
        self.ui.submit_btn.clicked.connect(self.handle_submit)
        self.ui.clear_btn.clicked.connect(self.handle_clear)
        
        # 连接自定义信号
        self.ui.file_selected.connect(self.handle_file_selected)
    
    @pyqtSlot()
    def handle_submit(self):
        """处理提交按钮点击 - 槽函数"""
        text = self.ui.input_field.text()
        if text:
            self.ui.output_area.append(f"输入内容: {text}")
        else:
            self.ui.output_area.append("错误: 输入内容为空")
        self.ui.input_field.clear()
    
    @pyqtSlot(str)
    def handle_file_selected(self, file_path: str):
        """处理文件选择 - 带参数的槽函数"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                self.ui.output_area.append(f"文件内容:\n{content}")
        except Exception as e:
            self.ui.output_area.append(f"错误: {str(e)}")
```

### 2.3 信号槽最佳实践

#### ✅ 推荐做法

1. **类型安全**: 使用 `@pyqtSlot` 装饰器确保类型安全
2. **命名规范**: 信号用过去时，槽函数用动词开头
3. **职责分离**: 视图只负责 UI，控制器处理业务逻辑
4. **错误处理**: 在槽函数中添加异常处理

```python
# ✅ 好的实践
class DataProcessor(QObject):
    # 类型明确的信号
    data_ready = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    @pyqtSlot(str)
    def process_file(self, file_path: str):
        try:
            # 处理逻辑
            result = self._read_file(file_path)
            self.data_ready.emit(result)
        except Exception as e:
            self.error_occurred.emit(str(e))
```

#### ❌ 避免的做法

```python
# ❌ 避免在视图中直接处理业务逻辑
class MainWindowUI(QWidget):
    def on_submit(self):
        # ❌ 视图层不应该包含业务逻辑
        result = complex_calculation(self.input_field.text())
        self.output_area.setText(result)
```

### 2.4 信号槽代码模板

#### 基础信号槽模板

```python
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot

class ExampleController(QObject):
    """信号槽使用模板"""
    
    # 自定义信号
    operation_completed = pyqtSignal(str, int)  # 消息, 结果码
    
    def __init__(self, ui_widget):
        super().__init__()
        self.ui = ui_widget
        self._setup_connections()
    
    def _setup_connections(self):
        """设置信号槽连接"""
        # 按钮信号
        self.ui.process_btn.clicked.connect(self._handle_process)
        
        # 自定义信号
        self.operation_completed.connect(self._handle_completion)
    
    @pyqtSlot()
    def _handle_process(self):
        """处理按钮点击"""
        try:
            # 模拟耗时操作
            result = self._perform_operation()
            self.operation_completed.emit("操作成功", result)
        except Exception as e:
            self.operation_completed.emit(f"操作失败: {e}", -1)
    
    @pyqtSlot(str, int)
    def _handle_completion(self, message: str, result_code: int):
        """处理操作完成"""
        if result_code == 0:
            self.ui.status_label.setText(f"✅ {message}")
        else:
            self.ui.status_label.setText(f"❌ {message}")
    
    def _perform_operation(self) -> int:
        """执行具体操作"""
        # 实际的业务逻辑
        return 0
```

---

## 3. 常用 PyQt 空间

### 3.1 基础组件使用

#### 📝 QLabel - 标签组件

```python
from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# 创建标签
title_label = QLabel("PyQt6 演示应用")

# 设置字体
title_label.setFont(QFont("Arial", 20))

# 设置对齐方式
title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

# 设置样式表
title_label.setStyleSheet("""
    QLabel {
        color: #2196F3;
        background-color: #f5f5f5;
        padding: 10px;
        border-radius: 5px;
    }
""")
```

#### 🔘 QPushButton - 按钮组件

```python
from PyQt6.QtWidgets import QPushButton

# 创建按钮
submit_btn = QPushButton("提交")
clear_btn = QPushButton("清空")
file_btn = QPushButton("选择文件")

# 设置按钮样式
submit_btn.setStyleSheet("""
    QPushButton {
        background-color: #4CAF50;
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #45a049;
    }
    QPushButton:pressed {
        background-color: #3d8b40;
    }
""")

# 禁用/启用按钮
submit_btn.setEnabled(True)   # 启用
submit_btn.setEnabled(False)  # 禁用
```

#### 📝 QLineEdit - 输入框组件

```python
from PyQt6.QtWidgets import QLineEdit

# 创建输入框
input_field = QLineEdit()

# 设置占位符文本
input_field.setPlaceholderText("请输入内容...")

# 设置最大长度
input_field.setMaxLength(100)

# 设置回显模式（密码输入）
input_field.setEchoMode(QLineEdit.EchoMode.Password)

# 获取和设置文本
text = input_field.text()           # 获取文本
input_field.setText("默认值")        # 设置文本
input_field.clear()                  # 清空文本

# 连接文本变化信号
input_field.textChanged.connect(self._on_text_changed)

def _on_text_changed(self, text: str):
    """文本变化回调"""
    print(f"当前输入: {text}")
```

#### 📄 QTextEdit - 文本编辑组件

```python
from PyQt6.QtWidgets import QTextEdit

# 创建文本编辑区域
output_area = QTextEdit()

# 设置只读模式
output_area.setReadOnly(True)

# 设置占位符文本
output_area.setPlaceholderText("输出内容将显示在这里...")

# 获取和设置文本
content = output_area.toPlainText()    # 获取纯文本
output_area.setPlainText("新内容")      # 设置纯文本

# 追加文本
output_area.append("新的行内容")

# 清空内容
output_area.clear()

# 设置样式
output_area.setStyleSheet("""
    QTextEdit {
        border: 2px solid #ddd;
        border-radius: 5px;
        padding: 10px;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        background-color: #fafafa;
    }
""")
```

### 3.2 布局管理

#### 📦 QVBoxLayout - 垂直布局

```python
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QLabel, QPushButton

# 创建垂直布局
main_layout = QVBoxLayout()

# 创建组件
title = QLabel("标题")
input_field = QLineEdit()
submit_btn = QPushButton("提交")
output_area = QTextEdit()

# 添加组件到布局
main_layout.addWidget(title)          # 添加组件
main_layout.addWidget(input_field)
main_layout.addWidget(submit_btn)
main_layout.addWidget(output_area)

# 设置布局间距
main_layout.setSpacing(10)            # 组件间距
main_layout.setContentsMargins(20, 20, 20, 20)  # 边距

# 应用布局到窗口
window = QWidget()
window.setLayout(main_layout)
```

#### 📦 QHBoxLayout - 水平布局

```python
from PyQt6.QtWidgets import QHBoxLayout, QPushButton

# 创建水平布局
button_layout = QHBoxLayout()

# 创建按钮
submit_btn = QPushButton("提交")
clear_btn = QPushButton("清空")
file_btn = QPushButton("选择文件")

# 添加按钮到布局
button_layout.addWidget(submit_btn)
button_layout.addWidget(clear_btn)
button_layout.addWidget(file_btn)

# 设置拉伸因子
button_layout.setStretch(0, 1)  # 第一个按钮拉伸因子为1
button_layout.setStretch(1, 1)  # 第二个按钮拉伸因子为1
button_layout.setStretch(2, 2)  # 第三个按钮拉伸因子为2（更宽）
```

### 3.3 对话框使用

#### 📁 QFileDialog - 文件选择对话框

```python
from PyQt6.QtWidgets import QFileDialog, QWidget

class FileHandler(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        # 创建文件选择按钮
        file_btn = QPushButton("选择文件")
        file_btn.clicked.connect(self._select_file)
    
    def _select_file(self):
        """选择文件"""
        # 打开文件选择对话框
        file_path, _ = QFileDialog.getOpenFileName(
            self,                              # 父窗口
            "选择文件",                         # 对话框标题
            "",                                 # 默认目录
            "All Files (*);;Text Files (*.txt);;Python Files (*.py)"  # 文件过滤器
        )
        
        if file_path:  # 用户选择了文件
            print(f"选择的文件: {file_path}")
            self._process_file(file_path)
    
    def _save_file(self):
        """保存文件对话框"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存文件",
            "output.txt",                       # 默认文件名
            "Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            print(f"保存到: {file_path}")
            # 执行保存操作
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("保存的内容")
    
    def _select_directory(self):
        """选择目录对话框"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "选择目录",
            ""  # 默认目录
        )
        
        if directory:
            print(f"选择的目录: {directory}")
```

#### ⚠️ QMessageBox - 消息对话框

```python
from PyQt6.QtWidgets import QMessageBox, QWidget

class MessageHandler(QWidget):
    def show_info(self):
        """显示信息对话框"""
        QMessageBox.information(
            self,                          # 父窗口
            "信息",                        # 标题
            "操作成功完成！",               # 内容
            QMessageBox.StandardButton.Ok   # 按钮
        )
    
    def show_warning(self):
        """显示警告对话框"""
        reply = QMessageBox.warning(
            self,
            "警告",
            "此操作可能导致数据丢失，是否继续？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            print("用户确认继续操作")
        else:
            print("用户取消操作")
    
    def show_error(self, error_message: str):
        """显示错误对话框"""
        QMessageBox.critical(
            self,
            "错误",
            f"操作失败：{error_message}",
            QMessageBox.StandardButton.Ok
        )
    
    def ask_question(self):
        """显示询问对话框"""
        reply = QMessageBox.question(
            self,
            "确认",
            "是否删除选中的项目？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        return reply == QMessageBox.StandardButton.Yes
```

### 3.4 样式和主题

#### 🎨 样式表 (QSS) 使用

```python
# 应用样式表
widget.setStyleSheet("""
    /* 全局样式 */
    QWidget {
        font-family: 'Microsoft YaHei UI', Arial;
        font-size: 12px;
    }
    
    /* 按钮样式 */
    QPushButton {
        background-color: #2196F3;
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        min-width: 80px;
    }
    
    QPushButton:hover {
        background-color: #1976D2;
    }
    
    QPushButton:pressed {
        background-color: #0D47A1;
    }
    
    QPushButton:disabled {
        background-color: #cccccc;
        color: #666666;
    }
    
    /* 输入框样式 */
    QLineEdit {
        border: 2px solid #E0E0E0;
        border-radius: 4px;
        padding: 8px;
        font-size: 14px;
    }
    
    QLineEdit:focus {
        border-color: #2196F3;
        outline: none;
    }
    
    /* 文本区域样式 */
    QTextEdit {
        border: 2px solid #E0E0E0;
        border-radius: 4px;
        padding: 10px;
        font-family: 'Consolas', monospace;
        background-color: #FAFAFA;
    }
""")
```

#### 🌙 暗色主题示例

```python
def apply_dark_theme(widget):
    """应用暗色主题"""
    widget.setStyleSheet("""
        QWidget {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        
        QPushButton {
            background-color: #404040;
            color: #ffffff;
            border: 1px solid #555555;
            padding: 8px 16px;
            border-radius: 4px;
        }
        
        QPushButton:hover {
            background-color: #505050;
        }
        
        QLineEdit, QTextEdit {
            background-color: #3c3c3c;
            color: #ffffff;
            border: 1px solid #555555;
            padding: 8px;
            border-radius: 4px;
        }
        
        QLineEdit:focus, QTextEdit:focus {
            border-color: #2196F3;
        }
    """)
```

---

## 4. 快速开始

### 4.1 环境搭建

#### 🐍 Python 环境要求

- **Python 版本**: 3.10 或更高
- **操作系统**: Windows 10+, macOS 10.15+, Ubuntu 20.04+

#### 📦 依赖安装

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 安装依赖
pip install PyQt6 pytest
```

### 4.2 运行应用

#### 🚀 启动方式

```bash
# 方式 1: 直接运行主模块
python -m app.main

# 方式 2: 运行入口文件
python app/main.py

# 方式 3: 在项目根目录运行
python app/main.py
```

#### 🐛 调试技巧

```python
# 在 main.py 中添加调试信息
def main():
    try:
        print("🚀 正在启动 PyQt6 应用...")
        app = QApplication(sys.argv)
        
        print("📱 正在创建主窗口...")
        window = MainWindow()
        
        print("✅ 窗口创建成功，正在显示...")
        window.show()
        
        print("🔄 进入事件循环...")
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
```

### 4.3 常见问题排查

#### 🔧 启动问题

**问题**: `ImportError: No module named 'PyQt6'`
```bash
# 解决方案
pip install PyQt6
```

**问题**: 应用启动后立即退出
```python
# 检查 main.py 中的窗口创建
window = MainWindow()
window.show()  # 确保调用了 show()
sys.exit(app.exec())  # 确保进入事件循环
```

#### 🎨 界面问题

**问题**: 样式表未生效
```python
# 检查资源文件路径
style_file = QFile(":/resources/styles/main_style.qss")
if not style_file.exists():
    print("❌ 样式表文件不存在")
```

**问题**: 信号槽不工作
```python
# 检查信号槽连接
self.ui.submit_btn.clicked.connect(self.handle_submit)

# 检查槽函数是否有 @pyqtSlot 装饰器
@pyqtSlot()
def handle_submit(self):
    pass
```

### 4.4 扩展功能示例

#### 📝 添加新功能步骤

1. **在视图中添加 UI 组件**
```python
# app/views/main_window.py
def init_ui(self):
    # 添加新的按钮
    self.new_btn = QPushButton("新功能")
    button_layout.addWidget(self.new_btn)
```

2. **在控制器中添加处理逻辑**
```python
# app/controllers/main_controller.py
def connect_signals(self):
    # 连接新按钮信号
    self.ui.new_btn.clicked.connect(self.handle_new_feature)

@pyqtSlot()
def handle_new_feature(self):
    # 实现新功能逻辑
    self.ui.output_area.append("新功能被触发")
```

3. **在配置中添加新设置**
```python
# app/config/settings.py
NEW_FEATURE_ENABLED: Final[bool] = True
NEW_FEATURE_TIMEOUT: Final[int] = 30
```

---

## 🎯 总结

这份快速指南涵盖了 PyQt6 开发的核心概念：

### ✅ 已掌握内容
- **MVP 架构模式**：清晰的分层结构
- **信号槽机制**：Qt 的事件通信核心
- **常用组件**：按钮、输入框、文本区域等
- **布局管理**：垂直和水平布局
- **对话框使用**：文件选择和消息对话框
- **样式设置**：QSS 样式表应用

### 🚀 下一步学习
- 阅读 `claude_development_guide.md` 获取完整开发指南
- 尝试修改现有功能，添加新特性
- 学习更多 PyQt 组件和高级功能
- 探索数据库集成和网络编程

### 💡 开发建议
- **先思考再编码**：明确需求再实现
- **小步快跑**：一次只实现一个小功能
- **及时测试**：每完成一个功能就测试
- **保持整洁**：遵循代码规范，及时重构

**🎉 祝您 PyQt6 开发之旅愉快！**

---

*如有问题或建议，欢迎反馈和贡献代码！*