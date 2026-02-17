#!/bin/bash
set -e

# Start X virtual framebuffer on display :0
Xvfb :0 -screen 0 800x600x24 &

# Start a lightweight window manager
fluxbox &

# Start x11vnc to expose the display over VNC
x11vnc -display :0 -nopw -forever -shared -rfbport 5900 -bg

# Ensure pygame uses the virtual display
export DISPLAY=:0

# Run the game
python snake.py
