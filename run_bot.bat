@echo off
REM Bot AI Assistant Launcher
REM Sets UTF-8 encoding for proper emoji display

echo Starting Bot AI Assistant...
echo.

REM Set console to UTF-8 code page
chcp 65001 >nul 2>&1

REM Run Bot
python main.py

pause

