"""
Hand Tracking Module
====================
This module handles hand detection and finger tracking using MediaPipe Tasks API.
Updated to work with MediaPipe 0.10.31+ (solutions API removed)
"""

import urllib.request
import os

def download_model():
    model_path = "hand_landmarker.task"
    if not os.path.exists(model_path):
        url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
        print("Downloading hand_landmarker.task...")
        urllib.request.urlretrieve(url, model_path)
        print("Download complete!")

# Download model on module import
download_model()

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks import python
from mediapipe import Image, ImageFormat


class HandTracker:
    """
    A class to handle hand detection and tracking using MediaPipe HandLandmarker.
    
    Attributes:
        mode (bool): Static image mode or video mode
        max_hands (int): Maximum number of hands to detect
        detection_confidence (float): Minimum confidence for hand detection
        tracking_confidence (float): Minimum confidence for hand tracking
        landmarker: MediaPipe HandLandmarker instance
    """
    
    def __init__(self, mode=False, max_hands=1, detection_confidence=0.7, tracking_confidence=0.7):
        """
        Initialize the HandTracker with MediaPipe HandLandmarker.
        
        Args:
            mode (bool): False for video mode, True for static image mode
            max_hands (int): Maximum number of hands to detect (default: 1)
            detection_confidence (float): Minimum confidence for detection (default: 0.7)
            tracking_confidence (float): Minimum confidence for tracking (default: 0.7)
        """
        self.mode = mode
        self.max_hands = max_hands
        self.detection_confidence = detection_confidence
        self.tracking_confidence = tracking_confidence
        
        # Landmark indices for easy reference (MediaPipe hand landmarks)
        self.WRIST = 0
        self.THUMB_CMC = 1
        self.THUMB_MCP = 2
        self.THUMB_IP = 3
        self.THUMB_TIP = 4
        self.INDEX_FINGER_MCP = 5
        self.INDEX_FINGER_PIP = 6
        self.INDEX_FINGER_DIP = 7
        self.INDEX_FINGER_TIP = 8
        self.MIDDLE_FINGER_MCP = 9
        self.MIDDLE_FINGER_PIP = 10
        self.MIDDLE_FINGER_DIP = 11
        self.MIDDLE_FINGER_TIP = 12
        self.RING_FINGER_MCP = 13
        self.RING_FINGER_PIP = 14
        self.RING_FINGER_DIP = 15
        self.RING_FINGER_TIP = 16
        self.PINKY_MCP = 17
        self.PINKY_PIP = 18
        self.PINKY_DIP = 19
        self.PINKY_TIP = 20
        
        # Initialize HandLandmarker using Tasks API
        self._initialize_landmarker()
        
        # Store latest results
        self.results = None
        self._latest_frame = None
        
        # Timestamp counter for video mode
        self._timestamp = 0
        self._frame_count = 0
    
    def _initialize_landmarker(self):
        """Initialize the MediaPipe HandLandmarker with current settings."""
        # Create base options - uses the built-in model
        base_options = python.BaseOptions(
            model_asset_path='hand_landmarker.task'
        )
        
        # Configure options
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=self.max_hands,
            min_hand_detection_confidence=self.detection_confidence,
            min_hand_presence_confidence=self.detection_confidence,
            min_tracking_confidence=self.tracking_confidence,
            running_mode=vision.RunningMode.IMAGE if self.mode else vision.RunningMode.VIDEO
        )
        
        # Create the landmarker
        self.landmarker = vision.HandLandmarker.create_from_options(options)
    
    def detect_hands(self, frame):
        """
        Detect hands in the given frame and return the processed results.
        
        Args:
            frame (numpy.ndarray): Input image/frame from camera (BGR format)
            
        Returns:
            HandLandmarkerResult: Results containing hand landmarks
        """
        self._latest_frame = frame
        
        # Convert BGR (OpenCV format) to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe Image object
        mp_image = Image(image_format=ImageFormat.SRGB, data=rgb_frame)
        
        # Process the frame to detect hands
        if self.mode:
            # Static image mode
            self.results = self.landmarker.detect(mp_image)
        else:
            # Video mode - use detect_for_video with incrementing timestamp
            self._frame_count += 1
            self._timestamp = self._frame_count * 33  # Assume ~30fps (33ms per frame)
            self.results = self.landmarker.detect_for_video(mp_image, timestamp_ms=self._timestamp)
        
        return self.results
    
    def draw_landmarks(self, frame, draw_connections=True, draw_tips_only=False):
        """
        Draw hand landmarks on the frame for visualization.
        
        Args:
            frame (numpy.ndarray): Input image/frame to draw on
            draw_connections (bool): Whether to draw connections between landmarks
            draw_tips_only (bool): If True, only draw fingertip landmarks
            
        Returns:
            numpy.ndarray: Frame with landmarks drawn
        """
        if self.results and self.results.hand_landmarks:
            for hand_landmarks in self.results.hand_landmarks:
                h, w, _ = frame.shape
                
                if draw_connections:
                    # Draw all landmarks and connections manually
                    self._draw_hand_connections(frame, hand_landmarks, w, h)
                elif draw_tips_only:
                    # Only draw the fingertip landmarks
                    tip_indices = [self.THUMB_TIP, self.INDEX_FINGER_TIP, 
                                   self.MIDDLE_FINGER_TIP, self.RING_FINGER_TIP, self.PINKY_TIP]
                    for idx in tip_indices:
                        landmark = hand_landmarks[idx]
                        cx, cy = int(landmark.x * w), int(landmark.y * h)
                        cv2.circle(frame, (cx, cy), 8, (0, 0, 255), cv2.FILLED)
        
        return frame
    
    def _draw_hand_connections(self, frame, hand_landmarks, w, h):
        """
        Draw hand landmarks and connections manually without mp.solutions.
        
        Args:
            frame: Image to draw on
            hand_landmarks: List of landmarks from Tasks API
            w: Image width
            h: Image height
        """
        # Define connections (pairs of landmark indices)
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),  # Index finger
            (0, 9), (9, 10), (10, 11), (11, 12),  # Middle finger
            (0, 13), (13, 14), (14, 15), (15, 16),  # Ring finger
            (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
            (5, 9), (9, 13), (13, 17)  # Palm
        ]
        
        # Draw connections
        for connection in connections:
            start_idx, end_idx = connection
            start = hand_landmarks[start_idx]
            end = hand_landmarks[end_idx]
            
            start_point = (int(start.x * w), int(start.y * h))
            end_point = (int(end.x * w), int(end.y * h))
            
            cv2.line(frame, start_point, end_point, (255, 0, 0), 2)
        
        # Draw landmarks
        for landmark in hand_landmarks:
            cx, cy = int(landmark.x * w), int(landmark.y * h)
            cv2.circle(frame, (cx, cy), 3, (0, 255, 0), cv2.FILLED)
    
    def get_finger_position(self, frame, finger_id=None):
        """
        Get the coordinates of a specific finger landmark.
        
        Args:
            frame (numpy.ndarray): Input image/frame (for coordinate conversion)
            finger_id (int): Landmark ID of the finger to track (default: 8 for index finger tip)
            
        Returns:
            tuple: (x, y) coordinates of the finger tip, or None if hand not detected
        """
        if finger_id is None:
            finger_id = self.INDEX_FINGER_TIP
        
        if self.results and self.results.hand_landmarks:
            # Get the first detected hand
            hand_landmarks = self.results.hand_landmarks[0]
            
            # Get the landmark for the specified finger
            landmark = hand_landmarks[finger_id]
            
            # Convert normalized coordinates (0-1) to pixel coordinates
            h, w, _ = frame.shape
            cx = int(landmark.x * w)
            cy = int(landmark.y * h)
            
            return (cx, cy)
        
        return None
    
    def get_index_finger_tip(self, frame):
        """
        Convenience method to get the index finger tip position.
        
        Args:
            frame (numpy.ndarray): Input image/frame
            
        Returns:
            tuple: (x, y) coordinates of index finger tip, or None if not detected
        """
        return self.get_finger_position(frame, self.INDEX_FINGER_TIP)
    
    def is_finger_raised(self, frame, finger_tip_id, finger_pip_id):
        """
        Check if a specific finger is raised by comparing tip and PIP positions.
        
        Args:
            frame (numpy.ndarray): Input image/frame
            finger_tip_id (int): Landmark ID of the finger tip
            finger_pip_id (int): Landmark ID of the finger PIP joint
            
        Returns:
            bool: True if finger is raised, False otherwise
        """
        if self.results and self.results.hand_landmarks:
            hand_landmarks = self.results.hand_landmarks[0]
            
            tip = hand_landmarks[finger_tip_id]
            pip = hand_landmarks[finger_pip_id]
            
            # For index finger: tip y < pip y means finger is raised (pointing up)
            return tip.y < pip.y
        
        return False
    
    def is_index_finger_raised(self, frame):
        """
        Check if the index finger is raised (extended).
        
        Args:
            frame (numpy.ndarray): Input image/frame
            
        Returns:
            bool: True if index finger is raised, False otherwise
        """
        return self.is_finger_raised(frame, self.INDEX_FINGER_TIP, self.INDEX_FINGER_PIP)
    
    def highlight_index_finger(self, frame, radius=10, color=(0, 0, 255), thickness=2):
        """
        Draw a circle around the index finger tip for visual feedback.
        
        Args:
            frame (numpy.ndarray): Input image/frame to draw on
            radius (int): Radius of the highlight circle (default: 10)
            color (tuple): BGR color of the circle (default: red)
            thickness (int): Thickness of circle border (default: 2)
            
        Returns:
            numpy.ndarray: Frame with highlighted index finger
        """
        position = self.get_index_finger_tip(frame)
        
        if position:
            cv2.circle(frame, position, radius, color, thickness)
            cv2.circle(frame, position, 4, (0, 255, 255), cv2.FILLED)
        
        return frame
    
    def release(self):
        """
        Release resources used by MediaPipe HandLandmarker.
        Should be called when done using the tracker.
        """
        if hasattr(self, 'landmarker'):
            self.landmarker.close()


# Example usage for testing this module independently
if __name__ == "__main__":
    """
    Test the HandTracker module independently.
    This will open the webcam and display hand tracking.
    Press 'Q' to quit.
    """
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    
    # Initialize hand tracker
    tracker = HandTracker()
    
    print("Hand Tracking Test - Press 'Q' to quit")
    
    while True:
        # Read frame from camera
        success, frame = cap.read()
        
        if not success:
            print("Failed to read from camera")
            break
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Detect hands
        results = tracker.detect_hands(frame)
        
        # Draw landmarks
        frame = tracker.draw_landmarks(frame, draw_connections=True)
        
        # Highlight index finger
        frame = tracker.highlight_index_finger(frame)
        
        # Get and display index finger position
        index_pos = tracker.get_index_finger_tip(frame)
        if index_pos:
            cv2.putText(frame, f"Index: {index_pos}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Display the frame
        cv2.imshow("Hand Tracking Test", frame)
        
        # Check for quit key
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Cleanup
    tracker.release()
    cap.release()
    cv2.destroyAllWindows()