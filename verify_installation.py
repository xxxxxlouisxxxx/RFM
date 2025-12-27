#!/usr/bin/env python
"""
Hand Tracking System - Verification & Testing Script
Tests all components of the hand tracking solution
"""

import sys
import subprocess
from pathlib import Path


class VerificationTest:
    """Test suite for hand tracking system"""
    
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.warnings = []
    
    def print_header(self, text):
        print(f"\n{'='*60}")
        print(f"  {text}")
        print(f"{'='*60}\n")
    
    def test_python_version(self):
        """Test Python version"""
        print("Testing Python version...", end=" ")
        version = sys.version_info
        if version.major >= 3 and version.minor >= 7:
            print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
            self.tests_passed += 1
            return True
        else:
            print(f"✗ Python {version.major}.{version.minor} (need 3.7+)")
            self.tests_failed += 1
            return False
    
    def test_import(self, module_name):
        """Test if a module can be imported"""
        print(f"Testing {module_name}...", end=" ")
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"✓ {module_name} ({version})")
            self.tests_passed += 1
            return True
        except ImportError as e:
            print(f"✗ {module_name} not found")
            print(f"  Error: {e}")
            self.tests_failed += 1
            return False
    
    def test_opencv_camera(self):
        """Test if camera is accessible"""
        print("Testing camera access...", end=" ")
        try:
            import cv2
            cap = cv2.VideoCapture(0)
            is_open = cap.isOpened()
            cap.release()
            
            if is_open:
                print("✓ Camera is accessible")
                self.tests_passed += 1
                return True
            else:
                print("✗ Camera not found")
                self.tests_failed += 1
                return False
        except Exception as e:
            print(f"✗ Camera test failed: {e}")
            self.tests_failed += 1
            return False
    
    def test_numpy_version(self):
        """Test NumPy version compatibility"""
        print("Testing NumPy version...", end=" ")
        try:
            import numpy as np
            version = tuple(map(int, np.__version__.split('.')[:2]))
            if version[0] < 2:
                print(f"✓ NumPy {np.__version__}")
                self.tests_passed += 1
                return True
            else:
                print(f"✗ NumPy {np.__version__} (need < 2.0)")
                self.tests_failed += 1
                return False
        except Exception as e:
            print(f"✗ NumPy test failed: {e}")
            self.tests_failed += 1
            return False
    
    def test_file_exists(self, filepath):
        """Test if a file exists"""
        path = Path(filepath)
        status = "✓" if path.exists() else "✗"
        print(f"{status} {filepath}")
        
        if path.exists():
            self.tests_passed += 1
            return True
        else:
            self.tests_failed += 1
            return False
    
    def test_hand_tracker_import(self):
        """Test if HandTracker can be imported"""
        print("Testing HandTracker import...", end=" ")
        try:
            # Add current directory to path
            sys.path.insert(0, str(Path(__file__).parent))
            from hand_tracking import HandTracker
            print("✓ HandTracker imported successfully")
            self.tests_passed += 1
            return True
        except Exception as e:
            print(f"✗ Failed to import HandTracker")
            print(f"  Error: {e}")
            self.tests_failed += 1
            return False
    
    def test_advanced_features_import(self):
        """Test if advanced features can be imported"""
        print("Testing Advanced Features import...", end=" ")
        try:
            sys.path.insert(0, str(Path(__file__).parent))
            from hand_tracking_advanced import HandTrackingAdvanced, HandTrackingAnalytics
            print("✓ Advanced features imported successfully")
            self.tests_passed += 1
            return True
        except Exception as e:
            print(f"✗ Failed to import advanced features")
            print(f"  Error: {e}")
            self.tests_failed += 1
            return False
    
    def test_mediapipe_hands(self):
        """Test MediaPipe Hands initialization"""
        print("Testing MediaPipe Hands...", end=" ")
        try:
            import mediapipe as mp
            hands = mp.solutions.hands.Hands()
            hands.close()
            print("✓ MediaPipe Hands initialized")
            self.tests_passed += 1
            return True
        except Exception as e:
            print(f"✗ MediaPipe Hands failed")
            print(f"  Error: {e}")
            self.tests_failed += 1
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        self.print_header("HAND TRACKING SYSTEM - VERIFICATION TEST")
        
        # System tests
        self.print_header("System Tests")
        self.test_python_version()
        self.test_numpy_version()
        self.test_opencv_camera()
        
        # Dependency tests
        self.print_header("Dependency Tests")
        self.test_import('cv2')
        self.test_import('numpy')
        self.test_import('mediapipe')
        
        # MediaPipe functionality
        self.print_header("MediaPipe Tests")
        self.test_mediapipe_hands()
        
        # File tests
        self.print_header("File Integrity Tests")
        files_to_check = [
            'hand_tracking.py',
            'hand_tracking_advanced.py',
            'hand_tracking_examples.py',
            'HAND_TRACKING_README.md',
            'DEPLOYMENT_GUIDE.md',
            'SOLUTION_SUMMARY.md'
        ]
        
        for filepath in files_to_check:
            self.test_file_exists(filepath)
        
        # Import tests
        self.print_header("Module Import Tests")
        self.test_hand_tracker_import()
        self.test_advanced_features_import()
        
        # Results
        self.print_results()
    
    def print_results(self):
        """Print test results summary"""
        self.print_header("TEST RESULTS SUMMARY")
        
        total = self.tests_passed + self.tests_failed
        
        print(f"Tests Passed:  {self.tests_passed}/{total}")
        print(f"Tests Failed:  {self.tests_failed}/{total}")
        
        if self.tests_failed == 0:
            print("\n✓ ALL TESTS PASSED!")
            print("\nYour hand tracking system is ready to use!")
            print("\nQuick start:")
            print("  python hand_tracking.py              # Run main application")
            print("  python hand_tracking_examples.py     # Try examples")
            return 0
        else:
            print(f"\n✗ {self.tests_failed} TEST(S) FAILED")
            print("\nPlease fix the issues above and try again.")
            print("\nFor help, see DEPLOYMENT_GUIDE.md")
            return 1


def main():
    """Main entry point"""
    try:
        tester = VerificationTest()
        exit_code = tester.run_all_tests()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
