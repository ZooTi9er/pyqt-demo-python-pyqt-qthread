# 🤝 贡献指南

<div align="center">

**欢迎为 PyQt 多线程编程教程项目做出贡献！**

我们感谢所有形式的贡献，包括但不限于：报告bug、改进文档、添加新功能或修复问题。

</div>

## 🎯 贡献方式

### 🐛 报告问题
- 发现bug或错误
- 文档错误或缺失
- 代码质量问题
- 功能建议

### 📝 改进文档
- 修正文档错误
- 添加更多示例
- 改进解释说明
- 翻译文档

### 💻 代码贡献
- 修复已知问题
- 添加新功能
- 性能优化
- 代码重构

### 🔧 测试改进
- 添加测试用例
- 改进测试覆盖率
- 自动化测试

## 🚀 快速开始

### 1. Fork 项目

1. 访问项目 GitHub 页面
2. 点击 "Fork" 按钮
3. 克隆你的 fork：
   ```bash
   git clone https://github.com/your-username/pyqt-tutorial.git
   cd pyqt-tutorial
   ```

### 2. 设置开发环境

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 3. 创建分支

```bash
# 创建并切换到新分支
git checkout -b feature/your-feature-name

# 或者修复bug
git checkout -b fix/issue-description
```

### 4. 进行更改

### 5. 提交更改

```bash
# 添加更改
git add .

# 提交更改
git commit -m "描述你的更改"

# 推送到你的fork
git push origin feature/your-feature-name
```

### 6. 创建 Pull Request

1. 访问你的 GitHub fork 页面
2. 点击 "New Pull Request"
3. 填写PR描述
4. 提交PR

## 📝 代码规范

### Python 代码风格

我们遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 规范：

#### 命名规范
```python
# 类名：大驼峰
class MyClass:
    pass

# 函数和变量：小写下划线
def my_function():
    my_variable = 123

# 常量：大写下划线
MAX_VALUE = 100

# 私有方法：前缀下划线
def _private_method(self):
    pass
```

#### 注释规范
```python
def complex_function(param1, param2):
    """
    函数的简短描述

    详细描述函数的功能、参数和返回值。

    Args:
        param1 (str): 参数1的描述
        param2 (int): 参数2的描述

    Returns:
        bool: 返回值的描述

    Raises:
        ValueError: 当参数无效时抛出
    """
    pass
```

#### 文件头部
```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
模块的简短描述

详细描述模块的功能和用途。
"""

import sys
from PyQt5.QtWidgets import QWidget
```

### 文档编写规范

#### Markdown 格式
- 使用标准的 Markdown 语法
- 添加适当的标题层级
- 使用代码块显示代码
- 添加表格和列表增强可读性

#### 示例代码
```python
# 提供完整的可运行示例
def example_function():
    """示例函数"""
    print("这是一个示例")
    return True

# 使用说明
# 要运行此示例：
# python example.py
```

## 🐛 Bug 报告

### 报告 Bug 前检查

1. 查看 [FAQ](FAQ.md) 中是否有解决方案
2. 搜索现有的 [Issues](https://github.com/your-repo/issues)
3. 确保使用的是最新版本

### Bug 报告模板

```markdown
**Bug 描述**
简要描述 bug

**复现步骤**
1. 运行 'python 00_hello_gui.py'
2. 点击按钮
3. 观察现象

**期望行为**
描述你期望发生什么

**实际行为**
描述实际发生了什么

**环境信息**
- 操作系统:
- Python 版本:
- PyQt 版本:

**附加信息**
- 错误截图
- 相关日志
```

## ✨ 功能请求

### 功能请求模板

```markdown
**功能描述**
简要描述你希望添加的功能

**解决的问题**
这个功能解决了什么问题？

**建议的实现方式**
描述你希望如何实现这个功能

**替代方案**
考虑过的替代解决方案

**附加信息**
- 相关文档
- 参考实现
```

## 📚 文档贡献

### 文档类型

1. **教程文档**: 新的学习路径或示例
2. **API 文档**: 新的 API 说明或示例
3. **FAQ 条目**: 常见问题和答案
4. **最佳实践**: 开发经验和技巧

### 文档编写指南

#### 目标受众
- 明确文档的目标读者
- 使用适当的语言和技术深度

#### 内容结构
1. **简介**: 简要介绍内容
2. **前提条件**: 需要的知识或工具
3. **步骤说明**: 详细的操作步骤
4. **代码示例**: 完整的示例代码
5. **注意事项**: 重要提醒或限制

#### 语言要求
- 使用简洁明了的语言
- 避免专业术语或提供解释
- 保持一致的格式和风格

## 🧪 测试指南

### 运行测试

```bash
# 运行所有测试
python -m pytest

# 运行特定测试
python -m pytest tests/test_example.py

# 生成覆盖率报告
python -m pytest --cov=tests
```

### 编写测试

#### 测试文件命名
```
tests/
├── test_00_hello_gui.py
├── test_01_basic_signal_slot.py
├── test_utils.py
└── conftest.py
```

#### 测试用例示例
```python
import unittest
from PyQt5.QtWidgets import QApplication
from PyQt5.QtTest import QTest
from PyQt5.QtCore import Qt

class TestBasicSignalSlot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication([])

    def setUp(self):
        self.window = MainWindow()

    def test_button_click(self):
        """测试按钮点击"""
        button = self.window.findChild(QPushButton, "startButton")
        self.assertIsNotNone(button)

        QTest.mouseClick(button, Qt.LeftButton)
        # 验证结果

    @classmethod
    def tearDownClass(cls):
        cls.app.quit()
```

## 🔄 Pull Request 流程

### PR 检查清单

提交 PR 前请确认：

- [ ] 代码符合项目规范
- [ ] 添加了必要的测试
- [ ] 更新了相关文档
- [ ] 通过了所有测试
- [ ] 提供了清晰的描述

### PR 描述模板

```markdown
## 变更类型
- [ ] Bug 修复
- [ ] 新功能
- [ ] 文档改进
- [ ] 代码重构
- [ ] 性能优化

## 变更描述
简要描述更改内容

## 相关 Issue
Fixes #123

## 测试
- [ ] 所有测试通过
- [ ] 手动测试通过

## 文档
- [ ] 更新了相关文档
- [ ] 添加了必要的注释

## 截图
如果适用，添加截图

## 检查清单
- [ ] 代码符合规范
- [ ] 添加了测试
- [ ] 更新了文档
```

### 审查流程

1. **自动检查**: CI 会自动运行测试和代码检查
2. **人工审查**: 维护者会审查代码和文档
3. **测试验证**: 确保所有测试通过
4. **合并**: 通过审查后合并到主分支

## 🏆 贡献者认可

### 贡献类型

#### 💻 代码贡献
- 修复 bug
- 添加新功能
- 性能优化
- 代码重构

#### 📝 文档贡献
- 改进教程
- 添加示例
- 修正错误
- 翻译文档

#### 🐛 问题报告
- 发现并报告 bug
- 提供复现步骤
- 建议解决方案

#### 🔧 工具改进
- 改进测试
- 自动化流程
- 开发工具

### 认可方式

- 在 README 中添加贡献者列表
- 在代码提交中注明贡献
- 在项目更新中致谢

## 📞 联系方式

### 项目维护者
- **主要维护者**: [姓名](mailto:email@example.com)
- **技术问题**: [GitHub Issues](https://github.com/your-repo/issues)
- **一般咨询**: [邮件列表](mailto:dev@your-repo.com)

### 社区
- **讨论区**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **QQ群**: [群号]
- **微信群**: [群二维码]

## 📜 行为准则

### 代码审查

- **建设性反馈**: 提供具体、可操作的建议
- **尊重他人**: 保持礼貌和专业
- **关注实质**: 专注于代码质量而非个人风格

### 沟通礼仪

- **及时响应**: 尽快回复评论和问题
- **清晰表达**: 使用清晰、准确的语言
- **耐心友好**: 对新手友好和耐心

### 冲突解决

- **项目优先**: 以项目利益为重
- **技术决策**: 依据技术 merits 做决定
- **共识驱动**: 寻求团队共识

## 🎉 致谢

感谢所有为本项目做出贡献的开发者和用户！

### 主要贡献者
- [贡献者1](https://github.com/contributor1)
- [贡献者2](https://github.com/contributor2)
- [贡献者3](https://github.com/contributor3)

### 特别感谢
- PyQt 开发团队
- Qt 社区
- 所有提供反馈的用户

---

## 📞 开始贡献

准备好贡献了吗？

1. **Fork 项目**并克隆到本地
2. **设置开发环境**
3. **选择一个问题**或功能
4. **创建分支**并开始工作
5. **提交 Pull Request**

我们期待你的贡献！🚀

<div align="center">

**📖 相关文档**：
[项目主页](README.md) • [快速入门](QUICK_START.md) • [用户指南](USER_GUIDE.md) • [常见问题](FAQ.md)

</div>