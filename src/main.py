"""
Word 财务报表填充工具 - 主入口
"""

import sys
import os

# 确保可以导入 src 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def setup_windows_dpi():
    """设置 Windows DPI 感知，解决高 DPI 显示模糊/过小问题"""
    if sys.platform == 'win32':
        try:
            import ctypes
            # 设置 DPI 感知模式
            # 2 = PROCESS_PER_MONITOR_DPI_AWARE (Windows 8.1+)
            # 1 = PROCESS_SYSTEM_DPI_AWARE
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except Exception:
                # Windows 8 或更早版本
                ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def main():
    # Windows DPI 设置必须在创建窗口之前
    setup_windows_dpi()

    from src.app import App
    app = App()
    app.run()


if __name__ == '__main__':
    main()
