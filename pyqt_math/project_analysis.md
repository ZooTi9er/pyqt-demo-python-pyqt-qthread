# 计算器项目分析文档

## 1. 架构设计
```mermaid
graph TD
    A[Main] --> B[CalculatorWindow]
    B --> C[CalculatorViewModel] 
    C --> D[BasicMathService]
    D --> E[MyMath]
```

### 架构特点
- **MVVM模式**：实现界面与业务逻辑解耦
- **依赖注入**：通过构造函数注入服务依赖
- **信号槽机制**：使用PyQt6的信号系统进行组件通信

## 2. 核心模块

### 2.1 界面层 (View)
- `CalculatorWindow`: 主窗口类，继承QMainWindow
- 职责：
  - UI组件管理
  - 用户输入处理
  - 结果显示

### 2.2 视图模型层 (ViewModel) 
- `CalculatorViewModel`: 核心业务逻辑处理
- 关键功能：
  - 数据验证
  - 计算触发
  - 错误处理
  - 结果通知

### 2.3 服务层 (Service)
- `IMathService`: 数学运算抽象接口
- `BasicMathService`: 具体实现(适配MyMath)

## 3. 关键实现逻辑

### 3.1 完整类关系图
```mermaid
classDiagram
    class CalculatorWindow{
        +QLineEdit input1
        +QLineEdit input2
        +QPushButton calc_btn
        +QLabel result_label
        +__init__(view_model)
        +_init_ui()
        +_connect_signals()
        +_on_calculate()
    }
    
    class CalculatorViewModel{
        +result_changed(str)
        +error_occurred(str)
        +calculate(a_str,b_str)
        +result : float
    }
    
    class BasicMathService{
        +_math : MyMath
        +divide(a,b)
        +add(a,b)
        +subtract(a,b)
        +multiply(a,b)
    }
    
    CalculatorWindow --> CalculatorViewModel
    CalculatorViewModel --> BasicMathService
```

### 3.2 详细调用时序
```mermaid
sequenceDiagram
    participant User
    participant UI as CalculatorWindow
    participant VM as CalculatorViewModel
    participant Service as BasicMathService
    participant Math as MyMath
    
    User->>UI: 输入数字并点击计算
    UI->>VM: calculate(a_str, b_str)
    VM->>VM: 验证输入格式
    VM->>Service: divide(a, b)
    Service->>Math: divide(a, b)
    Math-->>Service: 返回结果
    alt 计算成功
        Service-->>VM: 返回结果
        VM->>VM: 更新_result
        VM->>UI: result_changed.emit(结果)
    else 计算失败
        Service-->>VM: 返回None
        VM->>UI: error_occurred.emit(错误信息)
    end
    UI->>User: 显示结果/错误
```

### 3.3 信号传递流程
```mermaid
graph LR
    A[用户操作] --> B[UI事件]
    B --> C[VM计算]
    C --> D[服务调用]
    D --> E[数学运算]
    E --> F[结果返回]
    F --> G[信号通知]
    G --> H[UI更新]
```

### 3.2 错误处理机制
- 三级错误处理：
  1. 输入验证(ViewModel)
  2. 运算错误捕获(Service)
  3. 未知异常处理(ViewModel)

## 4. 改进建议

### 4.1 当前不足
- 缺少单元测试
- 日志系统可配置性不足
- 界面布局固定不可调

### 4.2 优化方向
- 添加`pytest`测试框架
- 实现布局配置文件
- 增加计算历史功能

## 5. 扩展计划

### 5.1 功能扩展
- 支持更多运算类型
- 添加科学计算模式
- 实现皮肤切换功能

### 5.2 架构演进
- 引入依赖注入框架
- 增加插件系统
- 支持WebAssembly版本