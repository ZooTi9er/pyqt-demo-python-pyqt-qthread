# 计算器应用重构计划

## 版本记录
| 版本 | 日期       | 作者 | 备注           |
|------|------------|------|----------------|
| 1.0  | 2025-04-21 | Roo  | 初始版本       |

## 背景分析
### 当前问题
1. **架构问题**  
   - UI逻辑与业务逻辑高度耦合（main.py:17-76）
   - 缺乏分层设计，难以扩展新功能
   - 错误处理分散在多个位置（main.py:60-65）

2. **代码质量**  
   - MyMath类未实现接口抽象（mymath.py:15-51）
   - 缺少单元测试覆盖
   - 日志配置需要优化（mymath.py:6-10）

## 新架构设计
```mermaid
graph TD
    A[界面层] --> B[视图模型]
    B --> C[服务层]
    C --> D[基础数学库]
    B --> E[错误处理中心]
    F[单元测试] --> A
    F --> B
    F --> C
```

### 核心模块
| 模块           | 职责                          | 对应文件                 |
|----------------|-------------------------------|--------------------------|
| CalculatorWindow | 界面元素管理                | view/calculator_window.py |
| CalculatorVM     | 业务逻辑处理/数据绑定       | view_model/calculator_vm.py |
| MathService      | 数学运算接口抽象            | service/math_service.py   |
| ErrorHandler     | 统一错误处理                | core/error_handler.py     |

## 实施步骤
### 第一阶段：架构调整（1天）
1. 创建项目目录结构：
   ```bash
   mkdir -p view view_model service core tests
   ```

2. 实现基础服务层：
   ```python
   # service/math_service.py
   from abc import ABC, abstractmethod

   class IMathService(ABC):
       @abstractmethod
       def divide(self, a: float, b: float) -> float:
           pass
   ```

### 第二阶段：代码迁移（2天）
1. 重构界面组件：
   ```python
   # view/calculator_window.py
   class CalculatorWindow(QMainWindow):
       def __init__(self):
           super().__init__()
           self.init_ui()
           
       def init_ui(self):
           self.setWindowTitle("新一代计算器")
           # ...原有UI组件初始化代码...
   ```

2. 实现数据绑定：
   ```python
   # view_model/calculator_vm.py
   class CalculatorVM(QObject):
       result_changed = pyqtSignal(str)
       
       def __init__(self, math_service: IMathService):
           super().__init__()
           self.math_service = math_service
   ```

## 质量保障
1. 测试覆盖率目标：
   | 模块         | 行覆盖率 | 分支覆盖率 |
   |--------------|----------|------------|
   | 视图模型     | 90%      | 85%        |
   | 服务层       | 100%     | 95%        |

2. 代码审查要点：
   - 符合PEP8规范
   - 类型注解覆盖率 ≥80%
   - 禁止出现魔法数字

## 风险控制
1. 回退方案：
   - 保留原main.py为legacy_main.py
   - 分阶段提交代码变更

2. 关键节点检查：
   - 每日构建验证
   - 界面自动化测试覆盖率 ≥70%