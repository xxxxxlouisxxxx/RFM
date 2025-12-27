# Hand Tracking System - Deployment & Testing Guide

## Quick Installation & Run

### 1. First Time Setup
```bash
# Navigate to project
cd /Users/f5202278/project

# Install/verify dependencies
pip install mediapipe opencv-python "numpy<2"

# Test installation
python -c "import mediapipe; import cv2; print('✓ Ready!')"
```

### 2. Run the Application
```bash
# Basic hand tracking
python hand_tracking.py

# Run interactive examples
python hand_tracking_examples.py
```

## System Requirements

- **OS**: macOS, Linux, or Windows
- **Python**: 3.7 or higher
- **Webcam**: Standard USB or built-in
- **RAM**: 2GB minimum
- **CPU**: Dual-core processor recommended

## File Structure

```
/Users/f5202278/project/
├── hand_tracking.py                    # Main application
├── hand_tracking_advanced.py           # Advanced features
├── hand_tracking_examples.py           # Example scripts
├── HAND_TRACKING_README.md            # Full documentation
└── DEPLOYMENT_GUIDE.md                # This file
```

## Verification Checklist

### Step 1: Import Check
```bash
python -c "import cv2; print(f'OpenCV: {cv2.__version__}')"
python -c "import mediapipe; print(f'MediaPipe: {mediapipe.__version__}')"
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"
```

Expected output:
```
OpenCV: 4.12.0
MediaPipe: 0.10.31
NumPy: 1.26.x (< 2.0)
```

### Step 2: Camera Access
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); print('✓ Camera accessible' if cap.isOpened() else '✗ Camera not found')"
```

### Step 3: Feature Test
Run the basic example:
```bash
python hand_tracking.py
```

Expected behavior:
- Window opens showing webcam feed
- Hand landmarks appear as blue circles when hand is visible
- FPS counter displays in top-left
- Gestures detected (OPEN_HAND, FIST, PEACE, UNKNOWN)

## Troubleshooting Checklist

### Issue: "Camera not found"
```bash
# Check available cameras
python -c "import cv2; [print(f'Camera {i}: {cv2.VideoCapture(i).isOpened()}') for i in range(3)]"

# Try different camera ID in code:
tracker.run(camera_id=1)  # or 2, etc.
```

### Issue: "ModuleNotFoundError: No module named 'mediapipe'"
```bash
# Reinstall dependencies
pip install --upgrade mediapipe opencv-python

# Check installation
pip list | grep -i media
```

### Issue: "AttributeError: _ARRAY_API not found"
```bash
# Fix NumPy version conflict
pip install "numpy<2"
pip uninstall numpy -y && pip install "numpy<1.26"
```

### Issue: "ImportError: libGL.so.1"
**For Linux systems:**
```bash
sudo apt-get install libgl1-mesa-glx libglib2.0-0
```

### Issue: Poor Hand Detection
1. **Improve lighting**: Ensure good ambient lighting
2. **Increase sensitivity**: Change `confidence_threshold` to 0.3
3. **Clear background**: Use solid background color
4. **Hand size**: Keep hand roughly 30-70% of frame
5. **Camera angle**: Position camera at arm's length

## Performance Optimization

### For Better FPS
```python
# Option 1: Reduce resolution
tracker.run(width=640, height=480)

# Option 2: Single hand tracking
tracker = HandTracker(max_hands=1)

# Option 3: Higher confidence threshold
tracker = HandTracker(confidence_threshold=0.7)

# Option 4: Process every 2nd frame
# (Add in processing loop)
if frame_count % 2 == 0:
    process_frame()
```

### For Better Accuracy
```python
# Option 1: Lower confidence threshold
tracker = HandTracker(confidence_threshold=0.3)

# Option 2: Higher resolution
tracker.run(width=1920, height=1080)

# Option 3: Multiple hands
tracker = HandTracker(max_hands=2)
```

## Usage Scenarios

### Scenario 1: Presentation Control
```python
# Use hand gestures to control slides
tracker = HandTracker(max_hands=1)
# Detect "POINT" to advance slides
# Detect "PEACE" to go back
# Detect "FIST" to pause
```

### Scenario 2: Gaming Input
```python
# Real-time hand position for game control
tracker = HandTracker(max_hands=2)
# Each hand = player control
# Gestures = special abilities
```

### Scenario 3: Accessibility Tool
```python
# Hand tracking for mouse control
tracker = HandTracker(max_hands=1)
# Use pinch gesture to click
# Use finger position for cursor
```

### Scenario 4: Virtual Meeting Effects
```python
# Add hand effects in video calls
tracker = HandTracker()
# Draw effects on hand landmarks
# Add gesture-based filters
```

## Advanced Configuration

### Custom Confidence Levels
```python
# High precision (strict detection)
tracker = HandTracker(confidence_threshold=0.8)

# Balanced (default)
tracker = HandTracker(confidence_threshold=0.5)

# High recall (detect everything)
tracker = HandTracker(confidence_threshold=0.2)
```

### Multi-hand Scenarios
```python
# For sign language recognition
tracker = HandTracker(max_hands=2, confidence_threshold=0.5)

# For single user control
tracker = HandTracker(max_hands=1, confidence_threshold=0.6)
```

### Custom Gesture Detection
```python
# Add to HandTracker class
def is_thumbs_up(self, landmarks):
    thumb = landmarks[4]
    wrist = landmarks[0]
    return thumb.y < wrist.y - 0.15

# Use in processing
if tracker.is_thumbs_up(landmarks):
    print("Thumbs Up!")
```

## Testing Procedures

### Unit Test: Hand Detection
```python
import mediapipe as mp
import cv2

hands = mp.solutions.hands.Hands()
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
print(f"Hands detected: {len(results.multi_hand_landmarks) if results.multi_hand_landmarks else 0}")
```

### Integration Test: Full Pipeline
```bash
python hand_tracking.py
# Show hands in frame
# Verify landmarks appear
# Check FPS is > 20
# Test gesture detection
# Verify screenshot save works
```

### Performance Test
```python
import time
tracker = HandTracker()

start = time.time()
# Run for 100 frames
# Calculate average FPS
elapsed = time.time() - start
fps = 100 / elapsed
print(f"Average FPS: {fps:.1f}")
```

## Deployment Checklist

- [ ] Python 3.7+ installed
- [ ] All dependencies installed (`pip list` shows mediapipe, opencv, numpy)
- [ ] NumPy version < 2.0
- [ ] Camera detected and working
- [ ] Basic tracking test passes
- [ ] Example scripts run without errors
- [ ] Documentation reviewed
- [ ] Custom gestures implemented (if needed)
- [ ] Performance is acceptable (> 20 FPS)
- [ ] Error handling works
- [ ] Frame saving works
- [ ] Graceful shutdown works (press 'q')

## Common Modifications

### 1. Add Custom Gesture
```python
class HandTracker:
    def is_custom_gesture(self, landmarks):
        # Your gesture logic here
        return True
    
    def detect_gestures(self, landmarks):
        # ... existing code ...
        if self.is_custom_gesture(landmarks):
            return "CUSTOM"
```

### 2. Change Output Device
```python
# Save to file instead of display
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('output.mp4', fourcc, 30.0, (1280, 720))
out.write(frame)
```

### 3. Add Statistics Tracking
```python
from collections import defaultdict
gesture_stats = defaultdict(int)

# In main loop
gesture = tracker.detect_gestures(landmarks)
gesture_stats[gesture] += 1

# Print stats on exit
for gesture, count in gesture_stats.items():
    print(f"{gesture}: {count}")
```

### 4. Network Integration
```python
import socket

# Send hand position over network
sock = socket.socket()
data = f"{landmark.x},{landmark.y},{landmark.z}"
sock.send(data.encode())
```

## Maintenance

### Regular Updates
```bash
# Check for updates
pip install --upgrade mediapipe opencv-python

# Test after updates
python hand_tracking.py
```

### Cleaning Cache
```bash
# Remove compiled files
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

### Performance Monitoring
```python
# Add to script to monitor performance
import psutil
import os

process = psutil.Process(os.getpid())
print(f"Memory: {process.memory_info().rss / 1024 / 1024:.1f} MB")
print(f"CPU: {process.cpu_percent():.1f}%")
```

## Support Resources

1. **MediaPipe Documentation**: https://mediapipe.dev/
2. **OpenCV Documentation**: https://docs.opencv.org/
3. **GitHub Issues**: Check for known issues
4. **Stack Overflow**: Search for specific errors

## Success Indicators

✓ Successfully implemented when:
- Hands are detected in real-time
- Landmarks visible as colored points
- Skeleton drawn connecting joints
- Gestures correctly identified
- FPS counter shows > 20 FPS
- Application runs for extended periods
- No crashes or memory leaks
- Can detect multiple hands
- Screenshot save works
- Clean shutdown on 'q' press

## Next Steps

1. **Customize**: Modify for your use case
2. **Deploy**: Integrate into your application
3. **Optimize**: Profile and improve performance
4. **Extend**: Add more gestures/features
5. **Test**: Verify with real-world scenarios

---

**Ready to track hands!** 🖐️ Start with:
```bash
python hand_tracking.py
```
