# Visual Encoder with RealSense

[![Python](https://custom-icon-badges.herokuapp.com/badge/Python-3572A5.svg?logo=Python&logoColor=white)]()
[![Linux](https://custom-icon-badges.herokuapp.com/badge/Linux-F6CE18.svg?logo=Linux&logoColor=white)]()
<img src="https://img.shields.io/badge/-Ubuntu-6F52B5.svg?logo=ubuntu&style=flat">
[![MIT](https://custom-icon-badges.herokuapp.com/badge/license-MIT-8BB80A.svg?logo=law&logoColor=white)]()

A real-time visual speed measurement system using Intel RealSense camera and optical flow analysis. This tool captures video frames, applies Farneback optical flow within a defined ROI, and calculates movement speed in mm/s with visual feedback.

## Prerequisites

- Python 3.8+
- [uv](https://github.com/astral-sh/uv) package manager
- Intel RealSense D400 series camera (or compatible)

## Installation

Clone the repository and install dependencies:
```bash
git clone https://github.com/R-Tatara/visual-encoder.git
cd visual-encoder
uv sync
```

## Usage

Run the visual encoder:
```bash
uv run python main.py
```

**Controls:**
- Press `q` to quit the application

**Output:**
- Live video feed with ROI overlay (green rectangle)
- Optical flow vectors visualized as yellow lines
- Real-time speed display in mm/s (top-left corner)

## Configuration

Key parameters can be adjusted in the source code:

- `WIDTH`, `HEIGHT`, `FPS`: Camera resolution and frame rate
- `MM_PER_PX`: Calibration factor for pixel-to-millimeter conversion
- `ROI`: Region of interest coordinates `(x, y, width, height)`
- `FB_PARAMS`: Farneback optical flow algorithm parameters

## License

MIT