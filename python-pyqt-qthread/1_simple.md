# PyQt5 中增加按钮并实现信号槽的步骤总结

1. 创建按钮控件

```python
self.init_button = QPushButton("初始化")  # 创建按钮并设置显示文本
```

2. 将按钮添加到布局中

```python
layout.addWidget(self.init_button)  # 将按钮添加到垂直布局中
```

3. 连接信号与槽

```python
self.init_button.clicked.connect(self.on_init_button_clicked)  # 将按钮点击信号连接到槽函数
```

4. 实现槽函数

```python
def on_init_button_clicked(self):
    """
    槽函数：处理初始化按钮点击事件
    当用户点击初始化按钮时，更新标签显示"初始化"
    """
    self.label.setText("初始化")  # 更新标签文本
    print("初始化按钮被点击了！")  # 控制台输出调试信息
```

## 完整流程图

```
创建按钮 → 添加到布局 → 连接信号槽 → 实现槽函数
    ↓         ↓         ↓         ↓
QPushButton → layout.addWidget → signal.connect → def slot_function()
```

## 关键点说明

- 信号 (Signal)：PyQt5 控件内置的事件，如 clicked、pressed、released 等
- 槽 (Slot)：响应信号的函数，可以是预定义的或自定义的函数
- 连接 (Connect)：使用 connect() 方法将信号与槽关联起来
- 事件循环：当用户交互触发信号时，Qt 会自动调用连接的槽函数

## 常见信号类型

- clicked - 鼠标点击并释放
- pressed - 鼠标按下
- released - 鼠标释放
- toggled - 切换状态（适用于可切换按钮）

这种信号槽机制是 PyQt5 编程的核心，它实现了界面组件与业务逻辑之间的解耦，使代码更加模块化和可维护。