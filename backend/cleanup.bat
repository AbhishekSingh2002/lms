@echo off
echo Cleaning up old FastAPI files...

REM Remove the app directory and its contents
rmdir /s /q app

REM Remove old database file
del /q instance\lms.db 2>nul

REM Remove any Python cache directories
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"

echo Cleanup complete!
pause
