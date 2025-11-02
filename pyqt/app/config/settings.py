"""应用配置设置"""
from typing import Final, List, Tuple

# 窗口设置
WINDOW_TITLE: Final[str] = "PyQt6 演示应用"
WINDOW_SIZE: Final[Tuple[int, int]] = (800, 600)

# 样式表路径
STYLESHEET_PATH: Final[str] = ":/resources/styles/main_style.qss"

# 文件对话框设置
FILE_FILTERS: Final[List[Tuple[str, str]]] = [
    ("All Files", "*"),
    ("Text Files", "*.txt"),
    ("Python Files", "*.py"),
]

# 日志设置
LOG_FORMAT: Final[str] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL: Final[str] = "INFO"