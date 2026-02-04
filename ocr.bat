@echo off
chcp 65001 > nul
echo NDL近代活字OCR工作流
echo =====================
echo.

if "%~1"=="" (
    echo 用法: ocr.bat ^<输入目录^> [输出目录]
    echo.
    echo 示例:
    echo   ocr.bat "C:\path\to\images"
    echo   ocr.bat "C:\path\to\images" "C:\path\to\output"
    echo.
    echo 输入目录应包含img子目录，里面放jpg/png图片
    exit /b 1
)

python "%~dp0run_ndlocr.py" %*
