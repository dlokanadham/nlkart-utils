@echo off
echo Running nlkart Notification Service...
cd /d "%~dp0.."
python notification_service.py
pause
