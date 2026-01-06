#!/usr/bin/env python3
"""
Camera Streaming Server
Streams camera feed over HTTP for viewing on PC
"""

import sys
sys.path.insert(0, '/home/eric/makerobo_code')

from flask import Flask, Response, render_template_string
from components.camera import Camera
import cv2
import time
from threading import Thread, Lock

app = Flask(__name__)

# Global camera instance
camera = None
frame_lock = Lock()
current_frame = None
streaming = True

def get_camera():
    """Get or initialize camera"""
    global camera
    if camera is None:
        camera = Camera(resolution=(640, 480))  # Lower resolution for streaming
    return camera

def capture_frames():
    """Background thread to capture frames"""
    global current_frame, streaming
    cam = get_camera()
    
    while streaming:
        frame = cam.capture_frame()
        if frame is not None:
            with frame_lock:
                current_frame = frame.copy()
        time.sleep(0.033)  # ~30 FPS

def generate_frames():
    """Generate MJPEG stream"""
    global current_frame
    
    while streaming:
        with frame_lock:
            if current_frame is None:
                continue
            frame = current_frame.copy()
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        
        # Yield frame in MJPEG format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.033)  # ~30 FPS

def generate_frames_with_detection():
    """Generate MJPEG stream with face detection"""
    global current_frame
    cam = get_camera()
    
    while streaming:
        with frame_lock:
            if current_frame is None:
                continue
            frame = current_frame.copy()
        
        # Detect faces and draw rectangles
        faces = cam.detect_faces(frame)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, 'Face', (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Add timestamp
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        
        # Yield frame in MJPEG format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.033)  # ~30 FPS

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Robot Camera Stream</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #1a1a1a;
            color: #fff;
            margin: 0;
            padding: 20px;
            text-align: center;
        }
        h1 {
            color: #4CAF50;
        }
        .container {
            max-width: 960px;
            margin: 0 auto;
        }
        .video-feed {
            border: 3px solid #4CAF50;
            border-radius: 8px;
            max-width: 100%;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        .controls {
            margin: 20px 0;
        }
        .btn {
            background: #4CAF50;
            color: white;
            border: none;
            padding: 12px 24px;
            margin: 5px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            text-decoration: none;
            display: inline-block;
        }
        .btn:hover {
            background: #45a049;
        }
        .info {
            background: #2a2a2a;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Robot Camera Live Stream</h1>
        
        <div class="info">
            <p><strong>Resolution:</strong> 640x480 | <strong>FPS:</strong> ~30</p>
            <p><strong>Server:</strong> {{ host }}:{{ port }}</p>
        </div>
        
        <img src="{{ url_for('video_feed') }}" class="video-feed" alt="Camera Stream">
        
        <div class="controls">
            <a href="{{ url_for('index') }}" class="btn">📹 Normal Stream</a>
            <a href="{{ url_for('index_detection') }}" class="btn">👤 Face Detection</a>
        </div>
        
        <div class="info">
            <p>Stream URL: http://{{ host }}:{{ port }}/video_feed</p>
            <p>Face Detection URL: http://{{ host }}:{{ port }}/video_feed_detection</p>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page with normal video stream"""
    import socket
    hostname = socket.gethostname()
    host_ip = socket.gethostbyname(hostname)
    return render_template_string(HTML_TEMPLATE, host=host_ip, port=5000)

@app.route('/detection')
def index_detection():
    """Page with face detection stream"""
    import socket
    hostname = socket.gethostname()
    host_ip = socket.gethostbyname(hostname)
    template = HTML_TEMPLATE.replace("{{ url_for('video_feed') }}", 
                                     "{{ url_for('video_feed_detection') }}")
    return render_template_string(template, host=host_ip, port=5000)

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/video_feed_detection')
def video_feed_detection():
    """Video streaming route with face detection"""
    return Response(generate_frames_with_detection(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    print("🎥 Camera Streaming Server")
    print("=" * 60)
    
    # Get IP address
    import socket
    hostname = socket.gethostname()
    host_ip = socket.gethostbyname(hostname)
    
    print(f"\n✅ Starting camera stream server...")
    print(f"   Server: http://{host_ip}:5000")
    print(f"   Normal stream: http://{host_ip}:5000/")
    print(f"   Face detection: http://{host_ip}:5000/detection")
    print(f"\n📱 Open this URL in your PC's web browser")
    print(f"   Press Ctrl+C to stop\n")
    
    # Start frame capture thread
    capture_thread = Thread(target=capture_frames, daemon=True)
    capture_thread.start()
    
    try:
        app.run(host='0.0.0.0', port=5000, threaded=True)
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped")
        streaming = False
        if camera:
            camera.cleanup()
