"""主窗口测试用例"""
import pytest
from PyQt6.QtWidgets import QApplication
from app.views.main_window import MainWindowUI

@pytest.fixture
def app():
    """PyQt应用fixture"""
    application = QApplication([])
    yield application
    application.quit()

def test_window_initialization(app):
    """测试窗口初始化"""
    window = MainWindowUI()
    assert window is not None
    assert window.layout() is not None

def test_ui_components(app):
    """测试UI组件存在性"""
    window = MainWindowUI()
    
    # 测试核心组件
    assert window.input_field is not None
    assert window.output_area is not None
    assert window.submit_btn is not None
    assert window.clear_btn is not None
    assert window.file_btn is not None

def test_signal_connections(app):
    """测试信号槽连接"""
    window = MainWindowUI()
    
    # 测试按钮点击信号
    assert window.submit_btn.receivers(window.submit_btn.clicked) > 0
    assert window.clear_btn.receivers(window.clear_btn.clicked) > 0
    assert window.file_btn.receivers(window.file_btn.clicked) > 0