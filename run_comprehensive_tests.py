#!/usr/bin/env python3
"""
Comprehensive Test Runner for Image Upload Feature
Runs both backend API tests and frontend E2E tests
"""

import sys
import os
import subprocess
import time
from datetime import datetime

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_section(title):
    """Print a formatted section header"""
    print(f"\n🔸 {title}")
    print("-" * 50)

def check_dependencies():
    """Check if all required dependencies are installed"""
    print_section("Checking Dependencies")
    
    missing_deps = []
    
    # Check Python packages
    try:
        import requests
        print("✅ requests - OK")
    except ImportError:
        missing_deps.append("requests")
        print("❌ requests - Missing")
    
    try:
        import selenium
        print("✅ selenium - OK")
    except ImportError:
        missing_deps.append("selenium")
        print("❌ selenium - Missing")
    
    try:
        from PIL import Image
        print("✅ Pillow (PIL) - OK")
    except ImportError:
        missing_deps.append("Pillow")
        print("❌ Pillow (PIL) - Missing")
    
    # Check ChromeDriver (using webdriver-manager)
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        print("✅ webdriver-manager - OK (will auto-download ChromeDriver)")
    except ImportError:
        missing_deps.append("webdriver-manager")
        print("❌ webdriver-manager - Missing")
    
    if missing_deps:
        print(f"\n❌ Missing dependencies: {', '.join(missing_deps)}")
        print("\n💡 Installation instructions:")
        if any(dep in missing_deps for dep in ["requests", "selenium", "Pillow"]):
            print("   pip install requests selenium Pillow")
        if "ChromeDriver" in missing_deps:
            print("   Download ChromeDriver from: https://chromedriver.chromium.org/")
            print("   Add ChromeDriver to your system PATH")
        return False
    
    print("\n✅ All dependencies are available!")
    return True

def run_backend_tests():
    """Run backend API tests"""
    print_section("Running Backend API Tests")
    
    try:
        result = subprocess.run([
            sys.executable, "test_image_upload.py"
        ], cwd="C:/Users/kvs/Downloads/boutique-sync-view-main/boutique-sync-view-main",
           capture_output=True, text=True, timeout=120)
        
        print("Backend Test Output:")
        print(result.stdout)
        if result.stderr:
            print("Backend Test Errors:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("❌ Backend tests timed out")
        return False
    except Exception as e:
        print(f"❌ Failed to run backend tests: {e}")
        return False

def run_e2e_tests():
    """Run end-to-end tests"""
    print_section("Running End-to-End Tests")
    
    try:
        result = subprocess.run([
            sys.executable, "test_image_upload_e2e.py"
        ], cwd="C:/Users/kvs/Downloads/boutique-sync-view-main/boutique-sync-view-main",
           capture_output=True, text=True, timeout=300)
        
        print("E2E Test Output:")
        print(result.stdout)
        if result.stderr:
            print("E2E Test Errors:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("❌ E2E tests timed out")
        return False
    except Exception as e:
        print(f"❌ Failed to run E2E tests: {e}")
        return False

def create_test_report(backend_success, e2e_success):
    """Create a comprehensive test report"""
    print_header("COMPREHENSIVE TEST REPORT")
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"📅 Test Run Date: {timestamp}")
    
    print("\n📊 Test Results Summary:")
    print(f"   Backend API Tests: {'✅ PASSED' if backend_success else '❌ FAILED'}")
    print(f"   End-to-End Tests:  {'✅ PASSED' if e2e_success else '❌ FAILED'}")
    
    overall_success = backend_success and e2e_success
    
    if overall_success:
        print("\n🎉 OVERALL RESULT: ALL TESTS PASSED!")
        print("\n✅ Image Upload Feature Validation:")
        print("   ✅ Backend API endpoints working correctly")
        print("   ✅ File upload and validation working")
        print("   ✅ Database integration working")
        print("   ✅ Frontend UI components working")
        print("   ✅ End-to-end workflow complete")
        print("   ✅ Image display functionality working")
        
        print("\n🚀 READY FOR PRODUCTION!")
        print("   The image upload feature is fully implemented and tested.")
        print("   Users can now upload images with work orders and view them.")
        
    else:
        print("\n❌ OVERALL RESULT: SOME TESTS FAILED")
        print("\n⚠️ Issues Found:")
        if not backend_success:
            print("   ❌ Backend API issues detected")
        if not e2e_success:
            print("   ❌ Frontend/E2E issues detected")
        
        print("\n🔧 Recommended Actions:")
        print("   1. Check server startup and connectivity")
        print("   2. Verify all dependencies are installed")
        print("   3. Review error messages above")
        print("   4. Test manually if needed")
    
    return overall_success

def main():
    """Main test runner function"""
    print_header("BOUTIQUE IMAGE UPLOAD - COMPREHENSIVE TEST SUITE")
    print("🧪 Testing both Backend API and Frontend UI integration")
    
    # Check dependencies first
    if not check_dependencies():
        print("\n❌ Cannot proceed with tests due to missing dependencies")
        return False
    
    # Run tests
    backend_success = False
    e2e_success = False
    
    print_section("Test Execution Plan")
    print("1. Backend API Tests (test_image_upload.py)")
    print("2. End-to-End Tests (test_image_upload_e2e.py)")
    print("3. Generate comprehensive report")
    
    # Backend tests
    try:
        backend_success = run_backend_tests()
    except KeyboardInterrupt:
        print("\n⚠️ Backend tests interrupted by user")
    
    # E2E tests (only if user wants to continue)
    if backend_success:
        print("\n✅ Backend tests passed! Proceeding with E2E tests...")
        try:
            e2e_success = run_e2e_tests()
        except KeyboardInterrupt:
            print("\n⚠️ E2E tests interrupted by user")
    else:
        print("\n⚠️ Backend tests failed. Skipping E2E tests.")
        print("💡 Fix backend issues first, then run E2E tests separately.")
    
    # Generate report
    overall_success = create_test_report(backend_success, e2e_success)
    
    return overall_success

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Test suite interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        exit(1)
