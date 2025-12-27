"""
Real-time Hand Tracking Solution using MediaPipe and OpenCV
Detects and visualizes hand landmarks from webcam feed with advanced features
Compatible with MediaPipe 0.10.x
"""

import cv2
import numpy as np
import sys
from datetime import datetime
from collections import deque


class HandTracker:
    """A robust hand tracking system using MediaPipe and OpenCV"""
    
    def __init__(self, max_hands=2, confidence_threshold=0.5):
        """
        Initialize the hand tracker
        
        Args:
            max_hands: Maximum number of hands to detect
            confidence_threshold: Minimum confidence for detection
        """
        # Import MediaPipe HandLandmarker
        try:
            from mediapipe.tasks.python import vision
            from mediapipe.framework.formats import landmark_pb2
            import mediapipe as mp
            
            BaseOptions = vision.BaseOptions
            HandLandmarker = vision.HandLandmarker
            HandLandmarkerOptions = vision.HandLandmarkerOptions
            VisionRunningMode = vision.RunningMode
            
            # Create hand landmarker
            options = HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
                running_mode=VisionRunningMode.IMAGE,
                num_hands=max_hands,
                min_hand_detection_confidence=confidence_threshold,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            self.landmarker = HandLandmarker.create_from_options(options)
            self.Image = mp.Image
            self.ImageFormat = mp.ImageFormat
            
        except Exception as e:
            print(f"Error: Could not initialize MediaPipe HandLandmarker: {e}")
            print("Please ensure MediaPipe is properly installed")
            sys.exit(1)
        
        # Store configuration
        self.max_hands = max_hands
        self.confidence_threshold = confidence_threshold
        
        # Hand landmarks for reference
        self.hand_landmarks_names = [
            "Wrist", "Thumb_CMC", "Thumb_MCP", "Thumb_IP", "Thumb_Tip",
            "Index_MCP", "Index_PIP", "Index_DIP", "Index_Tip",
            "Middle_MCP", "Middle_PIP", "Middle_DIP", "Middle_Tip",
            "Ring_MCP", "Ring_PIP", "Ring_DIP", "Ring_Tip",
            "Pinky_MCP", "Pinky_PIP", "Pinky_DIP", "Pinky_Tip"
        ]
        
        # FPS calculation
        self.fps_queue = deque(maxlen=30)
        self.prev_frame_time = 0
    
    def is_hand_open(self, landmarks):
        """Detect if hand is open (all fingers extended)"""
        try:
            thumb_extended = landmarks[4].y < landmarks[3].y
            index_extended = landmarks[8].y < landmarks[7].y
            middle_extended = landmarks[12].y < landmarks[11].y
            ring_extended = landmarks[16].y < landmarks[15].y
            pinky_extended = landmarks[20].y < landmarks[19].y
            
            return sum([thumb_extended, index_extended, middle_extended, 
                       ring_extended, pinky_extended]) >= 4
        except:
            return False
    
    def is_fist(self, landmarks):
        """Detect if hand is closed in a fist"""
        try:
            palm_center = np.array([landmarks[0].x, landmarks[0].y])
            finger_tips = [landmarks[4], landmarks[8], landmarks[12], landmarks[16], landmarks[20]]
            
            distances = [
                np.sqrt((tip.x - palm_center[0])**2 + (tip.y - palm_center[1])**2)
                for tip in finger_tips
            ]
            
            return all(d < 0.1 for d in distances)
        except:
            return False
    
    def is_peace_sign(self, landmarks):
        """Detect peace/victory sign"""
        try:
            index_extended = landmarks[8].y < landmarks[7].y
            middle_extended = landmarks[12].y < landmarks[11].y
            ring_closed = landmarks[16].y > landmarks[15].y
            pinky_closed = landmarks[20].y > landmarks[19].y
            
            return index_extended and middle_extended and ring_closed and pinky_closed
        except:
            return False
    
    def detect_gestures(self, landmarks):
        """Detect hand gestures"""
        if self.is_fist(landmarks):
            return "FIST"
        elif self.is_peace_sign(landmarks):
            return "PEACE"
        elif self.is_hand_open(landmarks):
            return "OPEN_HAND"
        return "UNKNOWN"
    
    def draw_hand_info(self, frame, landmarks, handedness_label, gesture, hand_idx):
        """Draw hand information on frame"""
        h, w = frame.shape[:2]
        
        wrist = landmarks[0]
        wrist_pos = (int(wrist.x * w), int(wrist.y * h))
        
        # Draw hand label
        label = f"Hand {hand_idx + 1} ({handedness_label}) - {gesture}"
        cv2.putText(frame, label, (wrist_pos[0] - 80, wrist_pos[1] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw landmarks
        for idx, landmark in enumerate(landmarks):
            x, y = int(landmark.x * w), int(landmark.y * h)
            
            if idx in [4, 8, 12, 16, 20]:  # Finger tips
                cv2.circle(frame, (x, y), 5, (0, 255, 255), -1)
            else:
                cv2.circle(frame, (x, y), 3, (255, 0, 0), -1)
    
    def draw_connections(self, frame, landmarks):
        """Draw hand skeleton connections"""
        h, w = frame.shape[:2]
        
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20),
            (5, 9), (9, 13), (13, 17)
        ]
        
        for start, end in connections:
            p1 = (int(landmarks[start].x * w), int(landmarks[start].y * h))
            p2 = (int(landmarks[end].x * w), int(landmarks[end].y * h))
            cv2.line(frame, p1, p2, (0, 255, 0), 2)
    
    def process_frame(self, frame):
        """Process a frame and detect hands"""
        h, w = frame.shape[:2]
        
        try:
            # Convert to MediaPipe Image format
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = self.Image(
                image_format=self.ImageFormat.SRGB,
                data=rgb_frame
            )
            
            # Detect hands
            detection_result = self.landmarker.detect(mp_image)
            
            # Draw results
            if detection_result.landmarks:
                for hand_idx in range(len(detection_result.landmarks)):
                    landmarks = detection_result.landmarks[hand_idx]
                    handedness = detection_result.handedness[hand_idx][0]
                    
                    gesture = self.detect_gestures(landmarks)
                    self.draw_connections(frame, landmarks)
                    self.draw_hand_info(frame, landmarks, handedness.category_name, gesture, hand_idx)
        
        except Exception as e:
            print(f"Detection error: {e}")
        
        return frame
    
    def update_fps(self):
        """Update FPS calculation"""
        current_time = datetime.now()
        time_diff = (current_time - self.prev_frame_time).total_seconds()
        
        if time_diff > 0:
            fps = 1 / time_diff
            self.fps_queue.append(fps)
        
        self.prev_frame_time = current_time
        return np.mean(self.fps_queue) if self.fps_queue else 0
    
    def draw_ui(self, frame, fps):
        """Draw UI on frame"""
        h, w = frame.shape[:2]
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to exit | 's' to save", (10, h - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    
    def run(self, camera_id=0, width=1280, height=720):
        """Run hand tracking"""
        print("="*60)
        print("Real-time Hand Tracking System")
        print("="*60)
        
        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            print(f"Error: Could not open camera {camera_id}")
            return
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Camera opened: {actual_w}x{actual_h}")
        print("Press 'q' to exit, 's' to save frame")
        
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame = cv2.flip(frame, 1)
                frame = self.process_frame(frame)
                fps = self.update_fps()
                self.draw_ui(frame, fps)
                
                cv2.imshow("Hand Tracking", frame)
                frame_count += 1
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    filename = f"hand_tracking_{frame_count}.jpg"
                    cv2.imwrite(filename, frame)
                    print(f"Saved: {filename}")
        
        except KeyboardInterrupt:
            print("\nInterrupted")
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print(f"Processed {frame_count} frames")


def main():
    """Main entry point"""
    try:
        tracker = HandTracker(max_hands=2, confidence_threshold=0.5)
        tracker.run(camera_id=0, width=1280, height=720)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
