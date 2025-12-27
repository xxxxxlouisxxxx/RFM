"""
Quick Start Examples for Hand Tracking
Different use cases and integration examples
"""

import cv2
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from hand_tracking import HandTracker
from hand_tracking_advanced import HandTrackingAdvanced, HandTrackingAnalytics


def example_basic_tracking():
    """Example 1: Basic hand tracking"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Hand Tracking")
    print("="*60)
    print("This example demonstrates basic hand detection and visualization")
    print("Press 'q' to quit\n")
    
    tracker = HandTracker(max_hands=2, confidence_threshold=0.5)
    tracker.run(camera_id=0, width=1280, height=720)


def example_single_hand_tracking():
    """Example 2: Single hand tracking (faster)"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Single Hand Tracking (Optimized)")
    print("="*60)
    print("Tracks only 1 hand for faster processing")
    print("Press 'q' to quit\n")
    
    tracker = HandTracker(max_hands=1, confidence_threshold=0.6)
    tracker.run(camera_id=0, width=640, height=480)


def example_high_sensitivity():
    """Example 3: High sensitivity detection"""
    print("\n" + "="*60)
    print("EXAMPLE 3: High Sensitivity Detection")
    print("="*60)
    print("Detects hands even with lower visibility")
    print("Press 'q' to quit\n")
    
    tracker = HandTracker(max_hands=2, confidence_threshold=0.3)
    tracker.run(camera_id=0, width=1280, height=720)


def example_with_advanced_features():
    """Example 4: Advanced gesture detection"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Advanced Gesture Detection")
    print("="*60)
    print("Demonstrates advanced gestures: pinch, point, OK sign, wave")
    print("Press 'q' to quit\n")
    
    import mediapipe as mp
    
    tracker = HandTracker(max_hands=2, confidence_threshold=0.5)
    advanced = HandTrackingAdvanced()
    analytics = HandTrackingAnalytics()
    
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        model_complexity=1
    )
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    print("Running advanced gesture detection...")
    print("Look for: PINCH, POINT, OK_SIGN, WAVE gestures\n")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            
            # Detect hands
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    landmarks = hand_landmarks.landmark
                    
                    # Track hand
                    center_x, center_y = advanced.track_hand_center(landmarks)
                    
                    # Detect advanced gestures
                    poses = advanced.detect_hand_pose(landmarks)
                    
                    # Update analytics
                    analytics.update_stats(1, poses)
                    
                    # Display information
                    x, y = int(center_x * w), int(center_y * h)
                    cv2.putText(frame, f"Hand {idx + 1}", (x - 30, y - 20),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    
                    for pose in poses:
                        cv2.putText(frame, pose, (x - 30, y + 20),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
                    
                    # Draw trajectory
                    frame = advanced.draw_trajectory(frame)
            
            # Display frame
            cv2.imshow("Advanced Hand Tracking", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        analytics.print_report()


def example_video_file():
    """Example 5: Process video file instead of webcam"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Process Video File")
    print("="*60)
    
    video_path = input("Enter path to video file: ")
    
    if not Path(video_path).exists():
        print(f"Error: Video file not found: {video_path}")
        return
    
    import mediapipe as mp
    
    tracker = HandTracker(max_hands=2, confidence_threshold=0.5)
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"Processing video at {fps} FPS...")
    
    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process frame
            frame = tracker.process_frame(frame)
            
            # Display every 5th frame
            if frame_count % 5 == 0:
                cv2.imshow("Video Processing", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        print(f"Processed {frame_count} frames")


def example_gesture_counter():
    """Example 6: Count specific gestures"""
    print("\n" + "="*60)
    print("EXAMPLE 6: Gesture Counter")
    print("="*60)
    print("Counts occurrences of specific gestures")
    print("Make gestures: FIST, PEACE, OPEN_HAND")
    print("Press 'q' to quit and see statistics\n")
    
    import mediapipe as mp
    
    tracker = HandTracker(max_hands=2, confidence_threshold=0.5)
    analytics = HandTrackingAnalytics()
    
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            
            # Process frame
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)
            
            gesture_count = 0
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    gesture = tracker.detect_gestures(hand_landmarks.landmark)
                    analytics.update_stats(1, [gesture])
                    gesture_count += 1
            
            # Display current gestures
            cv2.putText(frame, f"Hands: {gesture_count}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Show gesture stats
            stats = analytics.get_gesture_stats()
            y_offset = 70
            for gesture, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
                cv2.putText(frame, f"{gesture}: {count}", (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 1)
                y_offset += 30
            
            cv2.imshow("Gesture Counter", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        analytics.print_report()


def main():
    """Main menu"""
    print("\n" + "="*60)
    print("HAND TRACKING - QUICK START EXAMPLES")
    print("="*60)
    print("\nAvailable Examples:")
    print("1. Basic Hand Tracking")
    print("2. Single Hand Tracking (Optimized)")
    print("3. High Sensitivity Detection")
    print("4. Advanced Gesture Detection")
    print("5. Process Video File")
    print("6. Gesture Counter")
    print("0. Exit")
    print("="*60)
    
    choice = input("\nSelect example (0-6): ").strip()
    
    examples = {
        '1': example_basic_tracking,
        '2': example_single_hand_tracking,
        '3': example_high_sensitivity,
        '4': example_with_advanced_features,
        '5': example_video_file,
        '6': example_gesture_counter,
    }
    
    if choice == '0':
        print("Exiting...")
        sys.exit(0)
    elif choice in examples:
        try:
            examples[choice]()
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("Invalid choice!")
    
    # Ask if user wants to run another example
    again = input("\nRun another example? (y/n): ").lower()
    if again == 'y':
        main()


if __name__ == "__main__":
    main()
