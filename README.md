# Snake (pygame)

A simple Snake game implemented with pygame.

Features added in this branch/commit:
- Gradient-style snake rendering (head -> tail)
- Expanding eat-dot visual effect when food is eaten
- Hold `Space` to temporarily increase snake speed (boost multiplier configurable)

Requirements
- Python 3.12+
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

Running on a Synology NAS (Docker)
- Build the image on your Synology or a build machine (use image platform matching your NAS CPU if necessary):
```bash
docker build -t snake-python:latest .
```
- Run the container and expose the VNC port (connect with a VNC client to view the game):
```bash
docker run --rm -p 5900:5900 --name snake-nas snake-python:latest
```
- Notes:
	- The container runs Xvfb + `x11vnc` and exposes display on port `5900`.
	- On ARM-based Synology models you may need to build the image with `buildx` or on the NAS itself to get compatible architecture.
	- If you prefer not to use VNC, you can modify `start.sh` to run headless logic or package a standalone build for a desktop.
