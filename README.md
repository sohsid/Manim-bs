# Triangulation with Four Satellites (Manim CE)

This Manim CE scene illustrates 2D triangulation (range intersection) using four satellites, highlighting how the fourth satellite allows solving for the receiver clock bias.

## Setup

1. Create a virtual environment (recommended) and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Ensure `ffmpeg` is installed on your system. On Ubuntu/Debian:

```bash
sudo apt-get update && sudo apt-get install -y ffmpeg
```

## Render

Render the scene with Manim CE:

```bash
manim -pqh triangulation_four_satellites.py TriangulationFourSatellites
```

- `-pqh` opens the video after rendering at high quality. For quicker iterations, use `-pql`.
- Output video will be in `media/videos/triangulation_four_satellites/1080p60/TriangulationFourSatellites.mp4` (path may vary by version/settings).

## File

- `triangulation_four_satellites.py`: Main scene.