# Real-Time Finger Drawing System

A Python application that enables drawing on a virtual whiteboard using hand gestures and finger tracking. The system uses computer vision to detect your hand through the webcam and tracks your index finger to draw lines on a digital canvas.

![Finger Drawing Demo](demo.gif)

## Features

- **Real-time Hand Tracking**: Uses MediaPipe Hands for accurate hand and finger detection
- **Intuitive Drawing**: Simply raise your index finger and move your hand to draw
- **Dual-Panel Interface**: 
  - Left panel shows live camera feed with hand tracking visualization
  - Right panel displays the virtual whiteboard where drawings appear
- **Smooth Drawing**: Lines follow your finger movements with anti-aliasing for smooth curves
- **Persistent Canvas**: Drawings remain on the whiteboard even when your hand leaves the frame
- **Keyboard Controls**:
  - **C** - Clear the whiteboard
  - **S** - Save your drawing as a PNG image
  - **Q** - Quit the application

## Demo

```
┌──────────────────────────────┬──────────────────────────────┐
│                              │                              │
│      Camera Feed             │     Virtual Whiteboard       │
│      (Hand Tracking)         │     (Your Drawings)          │
│                              │                              │
│   [Your hand with            │                              │
│    highlighted index         │      /\  /\                  │
│    finger]  ●                │     /  \/  \  <-- drawing    │
│                              │    /        \                │
│                              │                              │
│                              │                              │
├──────────────────────────────┴──────────────────────────────┤
│  Controls: [C]lear | [S]ave | [Q]uit    Status: DRAWING     │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
finger_drawing_project/
│
├── main.py                 # Main application entry point
├── hand_tracking.py        # Hand detection and finger tracking module
├── drawing_canvas.py       # Virtual whiteboard and drawing operations
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Module Descriptions

- **main.py**: Orchestrates the application, handles the main loop, UI rendering, and user input
- **hand_tracking.py**: Wraps MediaPipe Hands functionality for hand detection, landmark extraction, and finger position tracking
- **drawing_canvas.py**: Manages the drawing canvas, coordinate mapping, line drawing, and image saving

## Requirements

- Python 3.7 or higher
- Webcam (built-in or external)
- Dependencies:
  - OpenCV (>=4.5.0)
  - MediaPipe (>=0.8.0)
  - NumPy (>=1.19.0)

## Installation

### Step 1: Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd finger_drawing_project

# Or download and extract the ZIP file, then navigate to the folder
cd finger_drawing_project
```

### Step 2: Create a Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install opencv-python mediapipe numpy
```

## Usage

### Running the Application

```bash
python main.py
```

### How to Use

1. **Start the program** - Run `python main.py`
2. **Position yourself** - Sit in front of your webcam so your hand is visible
3. **Start drawing**:
   - Raise your **index finger** (pointing gesture)
   - Move your hand around to draw on the whiteboard
   - Lower your finger to stop drawing
4. **Controls**:
   - Press **C** to clear the whiteboard
   - Press **S** to save your drawing (saved to `drawings/` folder)
   - Press **Q** or **ESC** to quit

## Customization

### Changing Drawing Color

Edit `main.py` and modify the color setting:

```python
# Available colors in ColorPalette: RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, BLACK, GRAY, ORANGE, PURPLE
canvas.set_color(ColorPalette.get_color('BLUE'))  # Change to blue
```

Or use custom BGR values:

```python
canvas.set_color((255, 0, 0))  # Blue in BGR format
canvas.set_color((0, 255, 255))  # Yellow in BGR format
```

### Changing Line Thickness

```python
canvas.set_thickness(5)  # Thicker lines
```

### Changing Canvas Size

Edit the dimensions in `main.py`:

```python
PANEL_WIDTH = 800   # Default: 640
PANEL_HEIGHT = 600  # Default: 480
```


## License

This project is open source and available under the MIT License.

## Acknowledgments

- [MediaPipe](https://mediapipe.dev/) - Google's framework for hand tracking
- [OpenCV](https://opencv.org/) - Computer vision library
- [NumPy](https://numpy.org/) - Numerical computing


---

**Happy Drawing!** 🎨✋
