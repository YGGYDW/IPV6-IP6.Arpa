@echo off
REM 请以 ANSI 编码保存本文件以避免控制台中文乱码（中文 Windows 推荐 GBK/CP936）。
setlocal

set SCRIPT=%~dp0ip6_random_arpa.py

if not exist "%SCRIPT%" (
    echo 找不到 "%SCRIPT%". 請確認 ip6_random_arpa.py 與本批處理在同一文件夾。
    pause
    exit /b 1
)

REM 优先用 python，再用 py
python "%SCRIPT%"
if %errorlevel% equ 0 goto :FIN

py "%SCRIPT%"
if %errorlevel% equ 0 goto :FIN

echo 无法通过 python 或 py 启动脚本。请在命令行中运行：
echo     python "%SCRIPT%"
pause
exit /b 1

:FIN
endlocal
exit /b 0
