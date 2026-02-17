# Snake (pygame)

A simple Snake game implemented with pygame.

Features added in this branch/commit:
- Gradient-style snake rendering (head -> tail)
- Expanding eat-dot visual effect when food is eaten
- Hold `Space` to temporarily increase snake speed (boost multiplier configurable)

Requirements
- Python 3.8+
- pygame

Quick setup (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python snake.py
```

Quick setup (cmd.exe)
```cmd
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
python snake.py
```

Controls
- Arrow keys: move snake
- Space (hold): speed boost while pressed

Files
- `snake.py`: main game file
- `requirements.txt`: Python dependencies

Troubleshooting
- If `pygame` fails to install on Windows, try upgrading `pip` first:

```powershell
python -m pip install --upgrade pip
pip install pygame
```

If you want, I can also add a small `requirements-dev.txt` or package a runnable executable for Windows.
