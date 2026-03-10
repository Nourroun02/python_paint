"""
Main Application - Real-Time Finger Drawing System
===================================================
This is the main entry point for the finger drawing application.
It combines hand tracking and drawing canvas functionality to create
a real-time virtual whiteboard controlled by finger movements.

Usage:
    python main.py

Controls:
    C - Clear the whiteboard
    S - Save the drawing as an image
    Q - Quit the program
    1-5 - Change drawing colors (Red, Green, Blue, Yellow, Purple)
    E - Toggle eraser mode (or raise middle finger to erase)
"""

import cv2
import numpy as np
import time

# Import custom modules
from hand_tracking import HandTracker
from drawing_canvas import DrawingCanvas, ColorPalette


def create_dual_panel_display(camera_frame, canvas, panel_width=640, panel_height=480):
    """
    Create a combined display with camera feed and canvas side by side.
    
    Args:
        camera_frame (numpy.ndarray): Camera feed frame
        canvas (numpy.ndarray): Drawing canvas
        panel_width (int): Width for each panel
        panel_height (int): Height for each panel
        
    Returns:
        numpy.ndarray: Combined display image
    """
    # Resize frames to match panel dimensions
    camera_resized = cv2.resize(camera_frame, (panel_width, panel_height))
    canvas_resized = cv2.resize(canvas, (panel_width, panel_height))
    
    # Create combined display (horizontal concatenation)
    combined = np.hstack((camera_resized, canvas_resized))
    
    return combined


def draw_panel_labels(display, panel_width, panel_height):
    """
    Draw labels for each panel on the combined display.
    
    Args:
        display (numpy.ndarray): Combined display image
        panel_width (int): Width of each panel
        panel_height (int): Height of each panel
        
    Returns:
        numpy.ndarray: Display with labels drawn
    """
    # Label for camera feed (left panel)
    cv2.putText(display, "Camera Feed", (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    
    # Label for whiteboard (right panel)
    cv2.putText(display, "Virtual Whiteboard", (panel_width + 10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    
    return display


def draw_instructions(display, y_position=60):
    """
    Draw control instructions on the display.
    
    Args:
        display (numpy.ndarray): Display image to draw on
        y_position (int): Y position for instructions text
        
    Returns:
        numpy.ndarray: Display with instructions drawn
    """
    instructions = "Controls: [C]lear | [S]ave | [Q]uit | [1-5]Colors | [E]raser"
    cv2.putText(display, instructions, (10, y_position),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    return display


def draw_status_indicator(display, is_drawing, is_erasing, current_color_name, panel_width):
    """
    Draw a status indicator showing if the system is currently drawing.
    
    Args:
        display (numpy.ndarray): Display image
        is_drawing (bool): Whether currently drawing
        is_erasing (bool): Whether currently erasing
        current_color_name (str): Name of current color
        panel_width (int): Width of each panel (for positioning)
        
    Returns:
        numpy.ndarray: Display with status indicator
    """
    if is_erasing:
        status_text = "ERASING"
        status_color = (128, 128, 128)  # Gray
    elif is_drawing:
        status_text = f"DRAWING ({current_color_name})"
        status_color = (0, 255, 0)  # Green
    else:
        status_text = "NOT DRAWING"
        status_color = (0, 0, 255)  # Red
    
    # Draw status on the right panel (whiteboard)
    cv2.putText(display, status_text, (panel_width + 10, 60),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
    
    return display


def draw_fps(display, fps, position=(10, 90)):
    """
    Draw FPS counter on the display.
    
    Args:
        display (numpy.ndarray): Display image
        fps (float): Current frames per second
        position (tuple): Position for FPS text
        
    Returns:
        numpy.ndarray: Display with FPS counter
    """
    fps_text = f"FPS: {fps:.1f}"
    cv2.putText(display, fps_text, position,
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    
    return display


def draw_color_palette(display, current_color_index, panel_width):
    """
    Draw color palette indicator on the display.
    
    Args:
        display (numpy.ndarray): Display image
        current_color_index (int): Index of currently selected color
        panel_width (int): Width of each panel
        
    Returns:
        numpy.ndarray: Display with color palette
    """
    colors = [
        ("1:Red", (0, 0, 255)),
        ("2:Green", (0, 255, 0)),
        ("3:Blue", (255, 0, 0)),
        ("4:Yellow", (0, 255, 255)),
        ("5:Purple", (255, 0, 255))
    ]
    
    y_start = 90
    for i, (name, color) in enumerate(colors):
        y_pos = y_start + (i * 25)
        # Highlight current color
        thickness = 2 if i == current_color_index else 1
        scale = 0.5 if i == current_color_index else 0.4
        
        cv2.putText(display, name, (panel_width + 10, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness)
    
    return display


def draw_cursor(canvas, position, color, is_erasing=False):
    """
    Draw a cursor on the canvas to show current drawing position.
    
    Args:
        canvas (numpy.ndarray): Drawing canvas
        position (tuple): (x, y) cursor position
        color (tuple): Cursor color
        is_erasing (bool): Whether in eraser mode
        
    Returns:
        numpy.ndarray: Canvas with cursor drawn
    """
    if position is None:
        return canvas
    
    x, y = position
    
    if is_erasing:
        # Draw eraser cursor (square)
        size = 15
        cv2.rectangle(canvas, (x - size, y - size), (x + size, y + size), (128, 128, 128), 2)
        cv2.rectangle(canvas, (x - size, y - size), (x + size, y + size), (0, 0, 0), -1)
        cv2.putText(canvas, "ERASER", (x + 20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (128, 128, 128), 1)
    else:
        # Draw pen cursor (circle with crosshair)
        cv2.circle(canvas, (x, y), 8, color, 2)
        cv2.circle(canvas, (x, y), 2, (0, 0, 0), -1)
        # Crosshair
        cv2.line(canvas, (x - 12, y), (x + 12, y), color, 1)
        cv2.line(canvas, (x, y - 12), (x, y + 12), color, 1)
    
    return canvas


def main():
    """
    Main function to run the finger drawing application.
    
    This function:
    1. Initializes the webcam and hand tracker
    2. Creates the drawing canvas
    3. Runs the main loop processing frames
    4. Handles user input and drawing logic
    5. Manages cleanup on exit
    """
    print("=" * 60)
    print("Real-Time Finger Drawing System")
    print("=" * 60)
    print("\nInitializing...")
    
    # Configuration
    PANEL_WIDTH = 640
    PANEL_HEIGHT = 480
    CAMERA_INDEX = 0  # Default camera (0 = built-in webcam)
    
    # Color palette
    colors = [
        ("RED", (0, 0, 255)),
        ("GREEN", (0, 255, 0)),
        ("BLUE", (255, 0, 0)),
        ("YELLOW", (0, 255, 255)),
        ("PURPLE", (255, 0, 255))
    ]
    current_color_index = 0
    
    # Initialize webcam
    print(f"Opening camera (index: {CAMERA_INDEX})...")
    cap = cv2.VideoCapture(CAMERA_INDEX)
    
    if not cap.isOpened():
        print("Error: Could not open camera!")
        print("Please check:")
        print("  - Is a webcam connected?")
        print("  - Is the camera being used by another application?")
        return
    
    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, PANEL_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, PANEL_HEIGHT)
    
    # Get actual camera resolution
    actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"Camera resolution: {actual_width}x{actual_height}")
    
    # Initialize hand tracker
    print("Initializing hand tracker...")
    hand_tracker = HandTracker(
        mode=False,                    # Video mode (not static image)
        max_hands=1,                   # Track only one hand
        detection_confidence=0.7,      # Minimum detection confidence
        tracking_confidence=0.7        # Minimum tracking confidence
    )
    
    # Initialize drawing canvas
    print("Initializing drawing canvas...")
    canvas = DrawingCanvas(
        width=PANEL_WIDTH,
        height=PANEL_HEIGHT,
        bg_color=(255, 255, 255)       # White background
    )
    
    # Set initial drawing color
    canvas.set_color(colors[current_color_index][1])
    
    # Eraser settings
    eraser_mode = False
    eraser_radius = 20
    
    print("\n" + "=" * 60)
    print("System Ready!")
    print("=" * 60)
    print("\nControls:")
    print("  C - Clear the whiteboard")
    print("  S - Save drawing as image")
    print("  Q - Quit the program")
    print("  1-5 - Change colors (Red, Green, Blue, Yellow, Purple)")
    print("  E - Toggle eraser mode")
    print("\nGestures:")
    print("  - Raise INDEX finger to draw")
    print("  - Raise MIDDLE finger to erase")
    print("  - Move hand to control cursor")
    print("=" * 60 + "\n")
    
    # Variables for FPS calculation
    prev_time = time.time()
    fps = 0
    
    # Drawing state
    was_drawing = False
    was_erasing = False
    
    # Main loop
    while True:
        # Read frame from camera
        success, frame = cap.read()
        
        if not success:
            print("Error: Failed to read frame from camera")
            break
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Detect hands in the frame
        results = hand_tracker.detect_hands(frame)
        
        # Get finger positions and states
        index_pos = hand_tracker.get_index_finger_tip(frame)
        index_raised = hand_tracker.is_index_finger_raised(frame)
        
        # Check for middle finger (for erasing)
        middle_pos = hand_tracker.get_finger_position(frame, hand_tracker.MIDDLE_FINGER_TIP)
        middle_raised = hand_tracker.is_finger_raised(frame, hand_tracker.MIDDLE_FINGER_TIP, hand_tracker.MIDDLE_FINGER_PIP)
        
        # Determine current tool position (prioritize index finger for drawing, middle for erasing)
        cursor_pos = None
        if middle_raised and eraser_mode:
            cursor_pos = middle_pos
        elif index_raised:
            cursor_pos = index_pos
        
        # Map coordinates to canvas
        canvas_cursor_pos = None
        if cursor_pos:
            canvas_x, canvas_y = canvas.map_coordinates(
                cursor_pos[0], cursor_pos[1],
                actual_width, actual_height
            )
            canvas_cursor_pos = (canvas_x, canvas_y)
        
        # Handle drawing/erasing logic
        if index_pos and index_raised and not eraser_mode:
            # Drawing mode
            canvas_x, canvas_y = canvas.map_coordinates(
                index_pos[0], index_pos[1],
                actual_width, actual_height
            )
            canvas_point = (canvas_x, canvas_y)
            
            if not was_drawing:
                canvas.start_drawing(canvas_point)
                was_drawing = True
            else:
                canvas.draw_line(canvas_point)
        elif middle_pos and middle_raised and eraser_mode:
            # Erasing mode
            canvas_x, canvas_y = canvas.map_coordinates(
                middle_pos[0], middle_pos[1],
                actual_width, actual_height
            )
            
            # Erase by drawing white circles
            cv2.circle(canvas.canvas, (canvas_x, canvas_y), eraser_radius, (255, 255, 255), -1)
            was_erasing = True
        else:
            # Stop drawing/erasing
            if was_drawing:
                canvas.stop_drawing()
                was_drawing = False
            was_erasing = False
        
        # Draw landmarks on camera frame for visualization
        frame = hand_tracker.draw_landmarks(frame, draw_connections=True)
        
        # Highlight fingers
        if index_raised:
            frame = hand_tracker.highlight_index_finger(frame, radius=12, color=(0, 255, 255))
        if middle_raised:
            # Highlight middle finger in different color
            middle_pixel_pos = hand_tracker.get_finger_position(frame, hand_tracker.MIDDLE_FINGER_TIP)
            if middle_pixel_pos:
                cv2.circle(frame, middle_pixel_pos, 12, (255, 0, 255), 2)
        
        # Get current canvas and draw cursor on it
        current_canvas = canvas.get_canvas().copy()
        if canvas_cursor_pos:
            cursor_color = (128, 128, 128) if eraser_mode else colors[current_color_index][1]
            current_canvas = draw_cursor(current_canvas, canvas_cursor_pos, cursor_color, eraser_mode)
        
        # Calculate FPS
        current_time = time.time()
        fps = 1 / (current_time - prev_time) if (current_time - prev_time) > 0 else 0
        prev_time = current_time
        
        # Create combined display
        display = create_dual_panel_display(frame, current_canvas, PANEL_WIDTH, PANEL_HEIGHT)
        
        # Add labels and UI elements
        display = draw_panel_labels(display, PANEL_WIDTH, PANEL_HEIGHT)
        display = draw_instructions(display)
        display = draw_status_indicator(display, was_drawing, was_erasing, colors[current_color_index][0], PANEL_WIDTH)
        display = draw_color_palette(display, current_color_index, PANEL_WIDTH)
        display = draw_fps(display, fps)
        
        # Show the combined display
        window_name = "Finger Drawing System"
        cv2.imshow(window_name, display)
        
        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            # Quit the program
            print("\nQuit command received. Exiting...")
            break
        elif key == ord('c'):
            # Clear the canvas
            canvas.clear_canvas()
            print("Canvas cleared by user")
        elif key == ord('s'):
            # Save the drawing
            filepath = canvas.save_canvas()
            if filepath:
                print(f"Drawing saved successfully!")
        elif key == ord('e'):
            # Toggle eraser mode
            eraser_mode = not eraser_mode
            status = "ON" if eraser_mode else "OFF"
            print(f"Eraser mode: {status}")
        elif key in [ord('1'), ord('2'), ord('3'), ord('4'), ord('5')]:
            # Change color
            color_idx = int(chr(key)) - 1
            if 0 <= color_idx < len(colors):
                current_color_index = color_idx
                canvas.set_color(colors[current_color_index][1])
                eraser_mode = False  # Disable eraser when changing color
                print(f"Color changed to: {colors[current_color_index][0]}")
    
    # Cleanup
    print("\nCleaning up resources...")
    hand_tracker.release()
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "=" * 60)
    print("Application closed. Thank you for using Finger Drawing System!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"\n\nError occurred: {e}")
        import traceback
        traceback.print_exc()
        cv2.destroyAllWindows()