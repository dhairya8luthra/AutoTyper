@echo off
echo Building Auto Typer executable (with console for debugging)...
echo.

REM Install PyInstaller if not already installed
pip install pyinstaller

REM Build the executable with console
pyinstaller --onefile --name="AutoTyper" --icon=NONE app.py

echo.
echo Build complete! Check the 'dist' folder for AutoTyper.exe
echo.
pause
