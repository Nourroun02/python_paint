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

### Tips for Best Results

- **Lighting**: Ensure good, even lighting on your hand
- **Background**: Use a plain background for better hand detection
- **Distance**: Keep your hand about 1-2 feet from the camera
- **Position**: Center your hand in the camera frame
- **Movement**: Move your hand smoothly for cleaner lines
- **Finger Position**: Keep your index finger clearly extended when drawing

## How It Works

### Hand Detection Pipeline

1. **Video Capture**: OpenCV captures frames from the webcam
2. **Hand Detection**: MediaPipe Hands processes each frame to detect hand landmarks
3. **Finger Tracking**: The system identifies the index fingertip (landmark #8)
4. **Coordinate Mapping**: Camera coordinates are mapped to canvas coordinates
5. **Drawing**: Lines are drawn on the canvas following the finger movement

### Drawing Logic

```
Frame Processing Loop:
  ├─ Capture frame from webcam
  ├─ Detect hand using MediaPipe
  ├─ Get index finger tip position
  ├─ Check if finger is raised (extended)
  │   ├─ If raised AND position valid:
  │   │   ├─ Map camera coords → canvas coords
  │   │   ├─ Draw line from previous point to current point
  │   │   └─ Update previous point
  │   └─ If not raised:
  │       └─ Stop drawing (reset previous point)
  ├─ Render camera feed with landmarks
  ├─ Combine camera + canvas in dual-panel view
  └─ Handle keyboard input
```

### MediaPipe Hand Landmarks

The hand is represented by 21 landmarks:

```
    8  (Index Finger Tip)  <-- Used for drawing
    |
    7
    |
    6
    |
5 - 0 (Wrist)
    |
   ... (Other fingers)
```

Landmark #8 (index finger tip) is used as the drawing cursor.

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

### Adjusting Detection Sensitivity

If hand detection is not working well, adjust confidence thresholds in `main.py`:

```python
hand_tracker = HandTracker(
    detection_confidence=0.5,  # Lower = more sensitive but may have false positives
    tracking_confidence=0.5    # Lower = more sensitive but less stable
)
```

## Troubleshooting

### Camera Not Opening

**Problem**: "Error: Could not open camera!"

**Solutions**:
- Check if webcam is connected
- Close other applications using the camera (Zoom, Skype, etc.)
- Try changing `CAMERA_INDEX` in `main.py`:
  ```python
  CAMERA_INDEX = 1  # Try 1, 2, etc. if you have multiple cameras
  ```

### Hand Not Detected

**Problem**: Hand landmarks not appearing

**Solutions**:
- Improve lighting conditions
- Move closer to camera
- Ensure hand is fully visible in frame
- Lower detection confidence threshold
- Try a plain background

### Drawing Not Smooth

**Problem**: Lines appear jagged or disconnected

**Solutions**:
- Ensure good lighting for better tracking
- Move your hand more slowly
- Check that your index finger is clearly extended
- The system requires finger to be "raised" (extended) to draw

### Low FPS / Lag

**Problem**: Application running slowly

**Solutions**:
- Close other applications to free up CPU
- Reduce camera resolution in `main.py`:
  ```python
  PANEL_WIDTH = 480
  PANEL_HEIGHT = 360
  ```
- Use a computer with better CPU (MediaPipe is CPU-intensive)

### Module Import Errors

**Problem**: "ModuleNotFoundError: No module named 'cv2'"

**Solution**:
```bash
pip install opencv-python mediapipe numpy
```

## Testing Individual Modules

Each module can be tested independently:

### Test Hand Tracking

```bash
python hand_tracking.py
```

This opens a window showing hand landmarks and index finger position.

### Test Drawing Canvas

```bash
python drawing_canvas.py
```

This opens a canvas where you can draw with your mouse.

## API Reference

### HandTracker Class

```python
from hand_tracking import HandTracker

tracker = HandTracker(
    mode=False,              # Video mode
    max_hands=1,             # Max hands to detect
    detection_confidence=0.7,
    tracking_confidence=0.7
)

# Detect hands in frame
results = tracker.detect_hands(frame)

# Get index finger position
position = tracker.get_index_finger_tip(frame)  # Returns (x, y) or None

# Check if finger is raised
is_raised = tracker.is_index_finger_raised(frame)  # Returns True/False

# Draw landmarks on frame
frame = tracker.draw_landmarks(frame)

# Cleanup
tracker.release()
```

### DrawingCanvas Class

```python
from drawing_canvas import DrawingCanvas

canvas = DrawingCanvas(width=640, height=480, bg_color=(255, 255, 255))

# Start drawing stroke
canvas.start_drawing((x, y))

# Draw line to new point
canvas.draw_line((new_x, new_y))

# Stop drawing
canvas.stop_drawing()

# Clear canvas
canvas.clear_canvas()

# Save drawing
canvas.save_canvas(filename="my_drawing.png")

# Get current canvas image
image = canvas.get_canvas()

# Map coordinates from camera to canvas
mapped = canvas.map_coordinates(cam_x, cam_y, cam_w, cam_h)
```

## Future Enhancements

Possible improvements for this project:

- [ ] **Multi-color support**: Change colors using hand gestures
- [ ] **Brush size control**: Adjust thickness with finger distance
- [ ] **Undo/Redo functionality**: Restore previous canvas states
- [ ] **Shape drawing**: Draw rectangles, circles with gestures
- [ ] **Eraser mode**: Use different finger to erase
- [ ] **Color picker**: Pick colors from palette using finger
- [ ] **Save/Load**: Save and reload drawing sessions
- [ ] **Multi-hand support**: Use two hands for advanced features

## Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source and available under the MIT License.

## Acknowledgments

- [MediaPipe](https://mediapipe.dev/) - Google's framework for hand tracking
- [OpenCV](https://opencv.org/) - Computer vision library
- [NumPy](https://numpy.org/) - Numerical computing

## Contact

For questions or suggestions, please open an issue on the repository.

---

**Happy Drawing!** 🎨✋
