# Auto Typer

A modern typing automation tool for Windows with realistic typing simulation.

## Features

- 📌 **Always on Top** - Pin window to stay visible while working
- ⚡ **Adjustable Speed** - Control typing speed (10-150 WPM)
- 🎯 **Error Simulation** - Add realistic typos and corrections (0-20%)
- ⏸️ **Pause/Resume** - Control typing flow
- 🎨 **Modern Dark UI** - Clean and professional interface
- ✅ **Preserves Formatting** - Maintains newlines, tabs, and indentation

## How to Use

1. **Enter Text**: Paste or type the text you want to auto-type in the text area
2. **Adjust Settings**:
   - Set typing speed (WPM - Words Per Minute)
   - Set error rate (percentage of intentional typos)
3. **Click Start**: You have 3 seconds to click where you want the text typed
4. **Control**: Use Pause/Resume or Stop buttons as needed

## Keyboard Shortcut

- Move mouse to top-left corner of screen to emergency stop (PyAutoGUI failsafe)

## Building from Source

### Requirements

- Python 3.7+
- Required packages: tkinter, pyautogui, threading, time, random, ctypes

### Install Dependencies

```bash
pip install pyautogui
```

### Run from Source

```bash
python app.py
```

### Build Executable

**Option 1: Build without console (recommended for distribution)**

```bash
build.bat
```

**Option 2: Build with console (for debugging)**

```bash
build_with_console.bat
```

The executable will be created in the `dist` folder.

## Distribution

The built executable (`AutoTyper.exe`) is standalone and can be shared with anyone on Windows. No Python installation required!

## Notes

- The window is pinned on top by default - click the 📌 button to unpin
- 3-second delay before typing starts - use this time to click in your target application
- All formatting (newlines, tabs, indentation) is preserved
- Works with any text input application

## License

Free to use and distribute.
