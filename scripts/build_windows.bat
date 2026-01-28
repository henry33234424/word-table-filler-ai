@echo off
REM Windows 打包脚本

cd /d "%~dp0\.."

echo 开始打包 Windows 版本...

REM 安装依赖
pip install -r requirements.txt

REM 打包
pyinstaller ^
    --name "Word表格模板填报工具" ^
    --windowed ^
    --onefile ^
    --add-data "src;src" ^
    --hidden-import="customtkinter" ^
    --hidden-import="pandas" ^
    --hidden-import="openpyxl" ^
    --hidden-import="numpy" ^
    --collect-all customtkinter ^
    src/main.py

echo 打包完成！
echo 输出文件: dist\Word表格模板填报工具.exe
pause
