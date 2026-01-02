#!/usr/bin/env python3
"""
Camera Module (Pi Camera Rev 1.3)
Computer vision with Picamera2 and OpenCV
"""

try:
    from picamera2 import Picamera2
    import cv2
    import numpy as np
    CAMERA_AVAILABLE = True
except ImportError:
    CAMERA_AVAILABLE = False
    print("⚠️  Picamera2/OpenCV not available")


class Camera:
    """Pi Camera controller with OpenCV integration"""
    
    def __init__(self, resolution: tuple = (640, 480)):
        """
        Initialize camera
        
        Args:
            resolution: (width, height) tuple for camera resolution
        """
        if not CAMERA_AVAILABLE:
            print("  ⚠️  Camera libraries not installed")
            self.camera = None
            return
        
        self.resolution = resolution
        self.camera = None
        self._setup()
        print("  ✓ Camera initialized")
    
    def _setup(self):
        """Configure camera"""
        try:
            self.camera = Picamera2()
            config = self.camera.create_preview_configuration(
                main={"size": self.resolution, "format": "RGB888"}
            )
            self.camera.configure(config)
            self.camera.start()
            
            # Let camera warm up
            import time
            time.sleep(2)
            
        except Exception as e:
            print(f"  ⚠️  Camera setup failed: {e}")
            self.camera = None
    
    def capture_frame(self) -> np.ndarray:
        """
        Capture single frame
        
        Returns:
            Numpy array containing BGR image
        """
        if not self.camera:
            return None
        
        try:
            frame = self.camera.capture_array()
            # Convert RGB to BGR for OpenCV
            return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        except Exception as e:
            print(f"⚠️  Frame capture failed: {e}")
            return None
    
    def detect_faces(self, frame: np.ndarray) -> list:
        """
        Detect faces in frame using Haar Cascade
        
        Args:
            frame: Input image frame
            
        Returns:
            List of (x, y, w, h) tuples for detected faces
        """
        if frame is None:
            return []
        
        # Load Haar Cascade
        cascade_path = '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(cascade_path)
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        return faces
    
    def draw_faces(self, frame: np.ndarray, faces: list) -> np.ndarray:
        """
        Draw rectangles around detected faces
        
        Args:
            frame: Input image frame
            faces: List of (x, y, w, h) face coordinates
            
        Returns:
            Frame with drawn rectangles
        """
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, 'Face', (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        return frame
    
    def save_image(self, frame: np.ndarray, filename: str):
        """
        Save frame to file
        
        Args:
            frame: Image frame to save
            filename: Output filename
        """
        if frame is not None:
            cv2.imwrite(filename, frame)
    
    def cleanup(self):
        """Clean up camera resources"""
        if self.camera:
            try:
                self.camera.stop()
                self.camera.close()
            except:
                pass
