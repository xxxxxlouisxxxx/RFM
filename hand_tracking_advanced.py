"""
Advanced Hand Tracking Features
Extended functionality for the hand tracking system
"""

import cv2
import numpy as np
from collections import deque


class HandTrackingAdvanced:
    """Advanced features for hand tracking"""
    
    def __init__(self):
        """Initialize advanced features"""
        self.finger_speed_history = {i: deque(maxlen=5) for i in range(21)}
        self.hand_trajectory = deque(maxlen=30)
        self.gesture_sequence = deque(maxlen=10)
        
    def calculate_finger_speed(self, landmarks):
        """Calculate speed of each finger"""
        speeds = {}
        for idx, landmark in enumerate(landmarks):
            if idx in self.finger_speed_history:
                history = self.finger_speed_history[idx]
                if len(history) > 0:
                    prev_point = history[-1]
                    distance = np.sqrt(
                        (landmark.x - prev_point[0])**2 + 
                        (landmark.y - prev_point[1])**2
                    )
                    speeds[idx] = distance
                
                history.append((landmark.x, landmark.y))
        
        return speeds
    
    def is_pinching(self, landmarks, threshold=0.05):
        """Detect pinching gesture (thumb and index close together)"""
        thumb_tip = np.array([landmarks[4].x, landmarks[4].y])
        index_tip = np.array([landmarks[8].x, landmarks[8].y])
        
        distance = np.linalg.norm(thumb_tip - index_tip)
        return distance < threshold
    
    def is_pointing(self, landmarks):
        """Detect pointing gesture (index extended, others closed)"""
        index_extended = landmarks[8].y < landmarks[7].y
        middle_closed = landmarks[12].y > landmarks[11].y
        ring_closed = landmarks[16].y > landmarks[15].y
        pinky_closed = landmarks[20].y > landmarks[19].y
        thumb_closed = landmarks[4].y > landmarks[3].y
        
        return index_extended and middle_closed and ring_closed and pinky_closed and thumb_closed
    
    def is_ok_sign(self, landmarks):
        """Detect OK sign (thumb and index forming circle)"""
        thumb_tip = np.array([landmarks[4].x, landmarks[4].y])
        index_tip = np.array([landmarks[8].x, landmarks[8].y])
        
        distance = np.linalg.norm(thumb_tip - index_tip)
        
        # Other fingers should be extended
        middle_extended = landmarks[12].y < landmarks[11].y
        ring_extended = landmarks[16].y < landmarks[15].y
        pinky_extended = landmarks[20].y < landmarks[19].y
        
        return distance < 0.05 and middle_extended and ring_extended and pinky_extended
    
    def calculate_hand_area(self, landmarks):
        """Calculate approximate hand area"""
        x_coords = [l.x for l in landmarks]
        y_coords = [l.y for l in landmarks]
        
        width = max(x_coords) - min(x_coords)
        height = max(y_coords) - min(y_coords)
        
        return width * height
    
    def track_hand_center(self, landmarks):
        """Track hand center position"""
        x_coords = [l.x for l in landmarks]
        y_coords = [l.y for l in landmarks]
        
        center_x = np.mean(x_coords)
        center_y = np.mean(y_coords)
        
        self.hand_trajectory.append((center_x, center_y))
        
        return center_x, center_y
    
    def get_hand_velocity(self):
        """Calculate hand velocity from trajectory"""
        if len(self.hand_trajectory) < 2:
            return 0
        
        current = self.hand_trajectory[-1]
        previous = self.hand_trajectory[0]
        
        distance = np.sqrt(
            (current[0] - previous[0])**2 + 
            (current[1] - previous[1])**2
        )
        
        return distance / len(self.hand_trajectory)
    
    def detect_gesture_sequence(self, gesture):
        """Track sequence of gestures"""
        self.gesture_sequence.append(gesture)
        return list(self.gesture_sequence)
    
    def is_wave(self, landmarks):
        """Detect waving gesture (hand moving side to side)"""
        trajectory = list(self.hand_trajectory)
        
        if len(trajectory) < 5:
            return False
        
        # Check if hand is oscillating left-right
        x_coords = [t[0] for t in trajectory[-5:]]
        y_coords = [t[1] for t in trajectory[-5:]]
        
        x_change = max(x_coords) - min(x_coords)
        y_change = max(y_coords) - min(y_coords)
        
        # Wave if more horizontal movement than vertical
        return x_change > y_change * 1.5
    
    def draw_trajectory(self, frame, color=(0, 255, 0), thickness=2):
        """Draw hand trajectory on frame"""
        h, w = frame.shape[:2]
        
        trajectory = list(self.hand_trajectory)
        
        for i in range(1, len(trajectory)):
            pt1 = (int(trajectory[i-1][0] * w), int(trajectory[i-1][1] * h))
            pt2 = (int(trajectory[i][0] * w), int(trajectory[i][1] * h))
            cv2.line(frame, pt1, pt2, color, thickness)
        
        return frame
    
    def draw_finger_speed(self, frame, speeds, landmarks, threshold=0.01):
        """Draw visual indicator of finger speed"""
        h, w = frame.shape[:2]
        
        for idx, speed in speeds.items():
            if idx < len(landmarks):
                landmark = landmarks[idx]
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                
                # Draw circle with size based on speed
                radius = max(3, min(15, int(speed * 100)))
                
                if speed > threshold:
                    color = (0, 0, 255)  # Red for fast movement
                else:
                    color = (0, 255, 0)  # Green for slow movement
                
                cv2.circle(frame, (x, y), radius, color, -1)
        
        return frame
    
    def estimate_hand_orientation(self, landmarks):
        """Estimate hand orientation (palm facing direction)"""
        wrist = np.array([landmarks[0].x, landmarks[0].y])
        middle_mcp = np.array([landmarks[9].x, landmarks[9].y])
        
        direction = middle_mcp - wrist
        angle = np.arctan2(direction[1], direction[0]) * 180 / np.pi
        
        if angle < 0:
            angle += 360
        
        return angle
    
    def is_resting(self, landmarks, threshold=0.001):
        """Detect if hand is resting (no movement)"""
        if len(self.hand_trajectory) < 2:
            return True
        
        velocity = self.get_hand_velocity()
        return velocity < threshold
    
    def calculate_finger_straightness(self, landmarks):
        """Calculate how straight each finger is"""
        straightness = {}
        
        # Define fingers: [[mcp, pip, dip, tip], ...]
        fingers = [
            [2, 3, 4],           # Thumb
            [5, 6, 7, 8],        # Index
            [9, 10, 11, 12],     # Middle
            [13, 14, 15, 16],    # Ring
            [17, 18, 19, 20]     # Pinky
        ]
        
        for finger_name, finger_indices in zip(
            ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky'],
            fingers
        ):
            if all(i < len(landmarks) for i in finger_indices):
                # Calculate deviation from straight line
                points = np.array([
                    [landmarks[i].x, landmarks[i].y] 
                    for i in finger_indices
                ])
                
                # Simple straightness: average distance from line
                start = points[0]
                end = points[-1]
                
                distances = []
                for p in points[1:-1]:
                    # Distance from point to line
                    dist = abs(
                        (end[1] - start[1]) * p[0] - 
                        (end[0] - start[0]) * p[1] + 
                        end[0] * start[1] - 
                        end[1] * start[0]
                    ) / np.linalg.norm(end - start)
                    distances.append(dist)
                
                straightness[finger_name] = 1 - np.mean(distances) if distances else 1
        
        return straightness
    
    def detect_hand_pose(self, landmarks):
        """Comprehensive hand pose detection"""
        poses = []
        
        # Check multiple gestures
        if self.is_pinching(landmarks):
            poses.append("PINCHING")
        
        if self.is_pointing(landmarks):
            poses.append("POINTING")
        
        if self.is_ok_sign(landmarks):
            poses.append("OK_SIGN")
        
        if self.is_wave(landmarks):
            poses.append("WAVING")
        
        if self.is_resting(landmarks):
            poses.append("RESTING")
        
        return poses if poses else ["NEUTRAL"]


class HandTrackingAnalytics:
    """Analytics and statistics for hand tracking"""
    
    def __init__(self):
        """Initialize analytics"""
        self.frame_count = 0
        self.hands_detected_count = 0
        self.gesture_counts = {}
        self.timing_stats = {
            'detection': [],
            'processing': [],
            'rendering': []
        }
    
    def update_stats(self, hands_count, gestures):
        """Update statistics"""
        self.frame_count += 1
        
        if hands_count > 0:
            self.hands_detected_count += 1
        
        for gesture in gestures:
            self.gesture_counts[gesture] = self.gesture_counts.get(gesture, 0) + 1
    
    def get_detection_rate(self):
        """Get percentage of frames with hands detected"""
        if self.frame_count == 0:
            return 0
        return (self.hands_detected_count / self.frame_count) * 100
    
    def get_gesture_stats(self):
        """Get gesture statistics"""
        return self.gesture_counts
    
    def print_report(self):
        """Print analytics report"""
        print("\n" + "="*50)
        print("HAND TRACKING ANALYTICS")
        print("="*50)
        print(f"Total Frames: {self.frame_count}")
        print(f"Detection Rate: {self.get_detection_rate():.1f}%")
        print(f"Hands Detected: {self.hands_detected_count}")
        print("\nGesture Distribution:")
        
        for gesture, count in sorted(
            self.gesture_counts.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            percentage = (count / self.frame_count) * 100
            print(f"  {gesture}: {count} ({percentage:.1f}%)")
        
        print("="*50 + "\n")
