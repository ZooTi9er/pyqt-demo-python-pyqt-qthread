# PyQt6 演示应用

## 项目概述
这是一个使用PyQt6构建的演示应用程序，展示了现代Python GUI开发的最佳实践。

## 功能特性
- 核心组件演示（按钮、输入框、标签等）
- 信号槽连接示例
- 文件操作对话框
- 响应式布局管理
- 样式表支持
- 完善的错误处理

## 环境要求
- Python 3.10+
- PyQt6

## 安装指南
```bash
pip install -r requirements.txt
```

## 运行应用
```bash
source .venv/bin/activate
python -m app.main
```

## 测试
```bash
pytest tests/
```

## 项目结构
```
project/
├── app/                # 应用代码
│   ├── controllers/    # 业务逻辑
│   ├── views/          # UI组件
│   ├── resources/      # 资源文件
│   ├── config/         # 配置设置
│   └── main.py         # 主入口
├── tests/              # 测试代码
├── docs/               # 项目文档
├── requirements.txt    # 依赖管理
└── .gitignore          # Git忽略规则
```

## 开发指南
1. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

2. 安装开发依赖
```bash
pip install -r requirements.txt
```

3. 运行测试
```bash
pytest tests/
```

## 贡献指南
1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证
MIT License