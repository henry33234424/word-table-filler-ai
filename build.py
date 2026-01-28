"""
跨平台打包脚本
用法: python build.py
"""

import subprocess
import sys
import os
import platform


def main():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)

    print(f"项目目录: {project_dir}")
    print(f"操作系统: {platform.system()}")

    # 安装依赖
    print("\n安装依赖...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    app_name = "Word表格模板填报工具"

    # 使用 onedir 模式（启动更快）而不是 onefile
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", app_name,
        "--windowed",
        # 不使用 --onefile，改用默认的 onedir 模式
        "--noconfirm",  # 覆盖已有文件
        "--clean",      # 清理临时文件

        # 必要的隐藏导入
        "--hidden-import", "customtkinter",
        "--hidden-import", "pandas",
        "--hidden-import", "openpyxl",
        "--hidden-import", "numpy",
        "--hidden-import", "tksheet",

        # 排除不需要的大型库
        "--exclude-module", "scipy",
        "--exclude-module", "matplotlib",
        "--exclude-module", "PIL",
        "--exclude-module", "PyQt5",
        "--exclude-module", "PyQt6",
        "--exclude-module", "PySide6",
        "--exclude-module", "IPython",
        "--exclude-module", "jupyter",
        "--exclude-module", "notebook",
        "--exclude-module", "pytest",
        "--exclude-module", "sphinx",
        "--exclude-module", "sqlalchemy",

        # 收集 customtkinter 资源
        "--collect-all", "customtkinter",
    ]

    # 根据操作系统设置 add-data 分隔符
    if platform.system() == "Windows":
        cmd.extend(["--add-data", "src;src"])
    else:
        cmd.extend(["--add-data", "src:src"])

    cmd.append("src/main.py")

    print("\n开始打包...")
    print(f"命令: {' '.join(cmd)}")

    result = subprocess.run(cmd)

    if result.returncode == 0:
        print("\n打包成功！")
        if platform.system() == "Windows":
            print(f"输出目录: dist\\{app_name}\\")
            print(f"运行: dist\\{app_name}\\{app_name}.exe")
        elif platform.system() == "Darwin":
            print(f"输出文件: dist/{app_name}.app")
        else:
            print(f"输出目录: dist/{app_name}/")
    else:
        print("\n打包失败！")
        sys.exit(1)


if __name__ == "__main__":
    main()
