# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 PyQt6 的演示应用程序，展示了现代 Python GUI 开发的最佳实践。项目采用 MVP (Model-View-Presenter) 架构模式，实现了视图与业务逻辑的清晰分离。

## 开发环境配置

### 环境要求
- Python 3.10+
- PyQt6 6.8.1+
- uv (依赖管理工具)

### 常用命令

#### 环境设置
```bash
# 创建虚拟环境（如果不存在）
uv venv .venv

# 激活虚拟环境
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# 安装依赖
uv pip install -r requirements.txt
```

#### 运行应用
```bash
# 方式1：直接运行主模块
python -m app.main

# 方式2：运行入口文件
python app/main.py

# 方式3：通过setup.py安装后运行（需要先安装）
pyqt-demo
```

#### 运行测试
```bash
# 运行所有测试
pytest tests/

# 运行特定测试文件
pytest tests/test_main_window.py

# 运行测试并显示覆盖率
pytest --cov=app tests/

# 详细输出
pytest -v tests/
```

#### 代码质量检查
```bash
# 类型检查
mypy app/

# 代码格式检查
flake8 app/
```

## 项目架构

### 目录结构
```
pyqt/
├── app/                    # 应用代码
│   ├── __init__.py
│   ├── main.py            # 主入口，组合视图和控制器
│   ├── config/            # 配置层
│   │   ├── __init__.py
│   │   └── settings.py    # 应用常量和配置
│   ├── controllers/       # 控制器层（业务逻辑）
│   │   ├── __init__.py
│   │   └── main_controller.py  # 主窗口业务逻辑
│   ├── views/             # 视图层（UI组件）
│   │   ├── __init__.py
│   │   └── main_window.py     # 主窗口UI实现
│   └── resources/         # 资源层
│       ├── resources.qrc  # Qt资源文件
│       └── styles/
│           └── main_style.qss  # 样式表
├── tests/                 # 测试代码
│   ├── __init__.py
│   └── test_main_window.py
├── docs/                  # 项目文档
├── pyproject.toml         # 项目配置和依赖
├── requirements.txt       # 依赖列表
└── setup.py              # 安装配置
```

### 架构模式

项目采用 **MVP (Model-View-Presenter)** 架构：

- **View (视图层)**: `app/views/main_window.py` - 负责UI组件的创建和显示，通过信号通知用户操作
- **Presenter (控制器层)**: `app/controllers/main_controller.py` - 处理业务逻辑，响应视图事件并更新UI
- **Model (模型层)**: 当前项目中数据模型较简单，业务逻辑直接在控制器中处理

### 数据流

1. 用户在UI中进行操作（点击按钮、输入文本等）
2. View层通过 `pyqtSignal` 发出信号
3. Controller层接收信号，执行相应业务逻辑
4. Controller层直接调用View层的公共方法更新UI
5. 配置数据从 `app/config/settings.py` 获取

## 开发规范

### 代码风格
- 遵循 PEP8 规范
- 使用类型提示 (`typing` 模块)
- 行长度限制为 119 字符
- 文件大小控制在 300 行以内
- 包含详细的中文文档字符串

### 信号槽连接
- 使用现代 PyQt6 语法连接信号槽
- 控制器负责连接视图的信号
- 使用 `@pyqtSlot` 装饰器标记槽函数

### 资源管理
- 样式表通过 Qt 资源系统 (`:/resources/...`) 加载
- 图标和静态资源放在 `app/resources/` 目录
- 使用 `resources.qrc` 编译资源文件

## 扩展指南

### 添加新功能
1. 在 `app/views/` 中创建新的UI组件
2. 在 `app/controllers/` 中创建对应的控制器
3. 在 `app/main.py` 中组合新的视图和控制器
4. 在 `tests/` 中添加相应的测试用例

### 修改配置
配置项集中在 `app/config/settings.py` 中：
- 窗口大小和标题
- 文件过滤器
- 日志格式等

### 添加依赖
在 `pyproject.toml` 中添加新的依赖，然后运行：
```bash
uv pip install -r requirements.txt
```

## 测试策略

### 测试结构
- 单元测试：使用 `pytest` 框架
- UI测试：测试组件初始化和信号连接
- 集成测试：测试视图和控制器的交互

### 测试最佳实践
- 使用 `pytest.fixture` 管理 QApplication 实例
- 测试UI组件的存在性和信号连接
- 模拟用户交互事件

## 常见问题

### 启动问题
如果应用无法启动，检查：
1. Python 版本是否 >= 3.10
2. 虚拟环境是否激活
3. PyQt6 是否正确安装

### 样式问题
如果样式表未生效：
1. 检查 `resources.qrc` 是否正确编译
2. 确认样式表路径是否正确
3. 查看控制台是否有资源加载错误

### 信号槽问题
如果信号槽不工作：
1. 确认信号已正确连接
2. 检查槽函数是否有 `@pyqtSlot` 装饰器
3. 验证信号参数类型是否匹配

## 打包部署

项目配置支持使用 PyInstaller 或 cx_Freeze 打包。详细的打包指南请参考 `docs/README.md`。

## 相关文档

- `docs/README.md` - 完整的项目说明
- `docs/architecture.md` - 详细的架构分析
- `docs/development_guide.md` - 开发指南和最佳实践