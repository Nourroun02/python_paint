"""
Drawing Canvas Module
=====================
This module implements the virtual whiteboard functionality for the finger
drawing system. It handles drawing operations, canvas management, and
coordinate mapping between camera view and whiteboard.
"""

import cv2
import numpy as np
from datetime import datetime
import os


class DrawingCanvas:
    """
    A class to manage the virtual whiteboard for finger drawing.
    
    Attributes:
        width (int): Width of the canvas in pixels
        height (int): Height of the canvas in pixels
        canvas (numpy.ndarray): The drawing canvas (white background)
        drawing_color (tuple): BGR color for drawing lines
        line_thickness (int): Thickness of drawing lines
        prev_point (tuple): Previous drawing point for continuous lines
        is_drawing (bool): Flag indicating if currently drawing
    """
    
    def __init__(self, width=640, height=480, bg_color=(255, 255, 255)):
        """
        Initialize the drawing canvas with specified dimensions.
        
        Args:
            width (int): Width of the canvas in pixels (default: 640)
            height (int): Height of the canvas in pixels (default: 480)
            bg_color (tuple): BGR color for background (default: white)
        """
        self.width = width
        self.height = height
        self.bg_color = bg_color
        
        # Create the blank canvas
        self.canvas = np.full((height, width, 3), bg_color, dtype=np.uint8)
        
        # Drawing settings
        self.drawing_color = (0, 0, 255)  # Default: Red
        self.line_thickness = 3
        
        # Drawing state
        self.prev_point = None
        self.is_drawing = False
        
        # Drawing history for undo functionality (optional)
        self.history = []
        self.max_history = 10
        
        print(f"Canvas initialized: {width}x{height}")
    
    def map_coordinates(self, camera_x, camera_y, camera_width, camera_height):
        """
        Map coordinates from camera frame to canvas coordinates.
        
        Args:
            camera_x (int): X coordinate in camera frame
            camera_y (int): Y coordinate in camera frame
            camera_width (int): Width of camera frame
            camera_height (int): Height of camera frame
            
        Returns:
            tuple: (canvas_x, canvas_y) mapped coordinates
        """
        # Scale coordinates from camera to canvas dimensions
        scale_x = self.width / camera_width
        scale_y = self.height / camera_height
        
        canvas_x = int(camera_x * scale_x)
        canvas_y = int(camera_y * scale_y)
        
        # Clamp to canvas boundaries
        canvas_x = max(0, min(canvas_x, self.width - 1))
        canvas_y = max(0, min(canvas_y, self.height - 1))
        
        return (canvas_x, canvas_y)
    
    def start_drawing(self, point):
        """
        Start a new drawing stroke at the given point.
        
        Args:
            point (tuple): (x, y) coordinates to start drawing
        """
        self.prev_point = point
        self.is_drawing = True
        # Save current state to history before new stroke
        self._save_state()
    
    def draw_line(self, current_point, color=None, thickness=None):
        """
        Draw a line from the previous point to the current point.
        
        Args:
            current_point (tuple): (x, y) current coordinates
            color (tuple): Optional BGR color (uses default if None)
            thickness (int): Optional line thickness (uses default if None)
            
        Returns:
            bool: True if line was drawn, False otherwise
        """
        if not self.is_drawing or self.prev_point is None:
            self.prev_point = current_point
            return False
        
        # Use default color and thickness if not specified
        draw_color = color if color is not None else self.drawing_color
        draw_thickness = thickness if thickness is not None else self.line_thickness
        
        # Draw line on canvas
        cv2.line(self.canvas, self.prev_point, current_point, 
                draw_color, draw_thickness, lineType=cv2.LINE_AA)
        
        # Update previous point
        self.prev_point = current_point
        
        return True
    
    def draw_at_point(self, point, color=None, radius=None):
        """
        Draw a circle at a specific point (useful for dots).
        
        Args:
            point (tuple): (x, y) coordinates to draw at
            color (tuple): Optional BGR color
            radius (int): Optional circle radius
        """
        draw_color = color if color is not None else self.drawing_color
        draw_radius = radius if radius is not None else self.line_thickness
        
        cv2.circle(self.canvas, point, draw_radius, draw_color, cv2.FILLED)
    
    def stop_drawing(self):
        """
        Stop the current drawing stroke.
        Call this when the finger is no longer detected.
        """
        self.prev_point = None
        self.is_drawing = False
    
    def clear_canvas(self):
        """
        Clear the entire canvas and reset to background color.
        """
        self.canvas[:] = self.bg_color
        self.prev_point = None
        self.is_drawing = False
        print("Canvas cleared")
    
    def save_canvas(self, filename=None, directory="drawings"):
        """
        Save the current canvas as an image file.
        
        Args:
            filename (str): Optional filename (auto-generated if None)
            directory (str): Directory to save the image (default: "drawings")
            
        Returns:
            str: Path to the saved file, or None if save failed
        """
        # Create directory if it doesn't exist
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")
        
        # Generate filename if not provided
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"drawing_{timestamp}.png"
        
        # Full path
        filepath = os.path.join(directory, filename)
        
        # Save the image
        success = cv2.imwrite(filepath, self.canvas)
        
        if success:
            print(f"Drawing saved to: {filepath}")
            return filepath
        else:
            print("Failed to save drawing")
            return None
    
    def get_canvas(self):
        """
        Get a copy of the current canvas.
        
        Returns:
            numpy.ndarray: Copy of the canvas
        """
        return self.canvas.copy()
    
    def set_color(self, color):
        """
        Set the drawing color.
        
        Args:
            color (tuple): BGR color tuple (e.g., (0, 0, 255) for red)
        """
        self.drawing_color = color
        print(f"Drawing color changed to: {color}")
    
    def set_thickness(self, thickness):
        """
        Set the line thickness.
        
        Args:
            thickness (int): Line thickness in pixels
        """
        self.line_thickness = max(1, thickness)
        print(f"Line thickness changed to: {self.line_thickness}")
    
    def add_label(self, label_text="Virtual Whiteboard", position=(10, 30),
                  font_scale=0.7, color=(0, 0, 0), thickness=2):
        """
        Add a label text to the canvas.
        
        Args:
            label_text (str): Text to display
            position (tuple): (x, y) position for text
            font_scale (float): Font scale factor
            color (tuple): BGR color for text
            thickness (int): Text thickness
            
        Returns:
            numpy.ndarray: Canvas with label drawn
        """
        canvas_with_label = self.canvas.copy()
        cv2.putText(canvas_with_label, label_text, position,
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
        return canvas_with_label
    
    def add_instructions(self, canvas, position=(10, 450), font_scale=0.5,
                        color=(100, 100, 100), thickness=1):
        """
        Add instruction text to the canvas.
        
        Args:
            canvas (numpy.ndarray): Canvas to draw on
            position (tuple): (x, y) position for text
            font_scale (float): Font scale factor
            color (tuple): BGR color for text
            thickness (int): Text thickness
            
        Returns:
            numpy.ndarray: Canvas with instructions drawn
        """
        instructions = "C: Clear | S: Save | Q: Quit"
        cv2.putText(canvas, instructions, position,
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
        return canvas
    
    def _save_state(self):
        """
        Save current canvas state to history (for undo functionality).
        Private method.
        """
        if len(self.history) >= self.max_history:
            self.history.pop(0)
        self.history.append(self.canvas.copy())
    
    def undo(self):
        """
        Undo the last drawing stroke (restore previous state).
        
        Returns:
            bool: True if undo was successful, False if no history available
        """
        if self.history:
            self.canvas = self.history.pop()
            print("Undo performed")
            return True
        print("Nothing to undo")
        return False
    
    def get_drawing_info(self):
        """
        Get information about the current drawing state.
        
        Returns:
            dict: Dictionary containing drawing state information
        """
        return {
            'is_drawing': self.is_drawing,
            'prev_point': self.prev_point,
            'color': self.drawing_color,
            'thickness': self.line_thickness,
            'canvas_size': (self.width, self.height)
        }


class ColorPalette:
    """
    Helper class to manage drawing colors.
    Provides predefined colors and color selection functionality.
    """
    
    # Predefined colors in BGR format (OpenCV default)
    COLORS = {
        'RED': (0, 0, 255),
        'GREEN': (0, 255, 0),
        'BLUE': (255, 0, 0),
        'YELLOW': (0, 255, 255),
        'CYAN': (255, 255, 0),
        'MAGENTA': (255, 0, 255),
        'BLACK': (0, 0, 0),
        'GRAY': (128, 128, 128),
        'ORANGE': (0, 165, 255),
        'PURPLE': (128, 0, 128)
    }
    
    @classmethod
    def get_color(cls, name):
        """
        Get a color by name.
        
        Args:
            name (str): Color name (e.g., 'RED', 'BLUE')
            
        Returns:
            tuple: BGR color tuple, or None if not found
        """
        return cls.COLORS.get(name.upper())
    
    @classmethod
    def get_all_colors(cls):
        """
        Get all available colors.
        
        Returns:
            dict: Dictionary of color names and their BGR values
        """
        return cls.COLORS.copy()


# Example usage for testing this module independently
if __name__ == "__main__":
    """
    Test the DrawingCanvas module independently.
    This will create a canvas and allow mouse drawing for testing.
    Press 'C' to clear, 'S' to save, 'Q' to quit.
    """
    # Create canvas
    canvas = DrawingCanvas(width=640, height=480)
    
    # Mouse callback for testing
    drawing = False
    
    def mouse_callback(event, x, y, flags, param):
        global drawing
        
        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
            canvas.start_drawing((x, y))
        elif event == cv2.EVENT_MOUSEMOVE:
            if drawing:
                canvas.draw_line((x, y))
        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False
            canvas.stop_drawing()
    
    # Create window and set mouse callback
    cv2.namedWindow("Canvas Test")
    cv2.setMouseCallback("Canvas Test", mouse_callback)
    
    print("Canvas Test - Click and drag to draw")
    print("Controls: C = Clear, S = Save, Q = Quit")
    
    while True:
        # Get canvas with label
        display = canvas.add_label("Canvas Test - Mouse Drawing")
        display = canvas.add_instructions(display)
        
        # Show canvas
        cv2.imshow("Canvas Test", display)
        
        # Wait for key press
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('c'):
            canvas.clear_canvas()
        elif key == ord('s'):
            canvas.save_canvas()
    
    cv2.destroyAllWindows()
