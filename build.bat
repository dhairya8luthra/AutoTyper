@echo off
echo Building Auto Typer executable...
echo.

REM Install PyInstaller if not already installed
pip install pyinstaller

REM Build the executable
pyinstaller --onefile --windowed --name="AutoTyper" --icon=NONE app.py

echo.
echo Build complete! Check the 'dist' folder for AutoTyper.exe
echo.
pause
