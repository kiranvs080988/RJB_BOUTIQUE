# Image Upload Feature - Comprehensive Testing Guide

## Overview

This guide covers the complete testing suite for the image upload feature in the Boutique Work Orders Management System. The feature allows users to upload images with work orders and view them later.

## 🧪 Test Suite Components

### 1. Backend API Test (`test_image_upload.py`)
- **Purpose**: Tests backend API endpoints independently
- **Coverage**: Image upload, work order creation, image retrieval
- **Requirements**: Backend server running on port 8000
- **Duration**: ~30 seconds

### 2. End-to-End Test (`test_image_upload_e2e.py`)
- **Purpose**: Tests complete frontend + backend integration using browser automation
- **Coverage**: UI interactions, form submission, image upload workflow
- **Requirements**: Both backend and frontend servers, ChromeDriver
- **Duration**: ~2-5 minutes

### 3. Comprehensive Test Runner (`run_comprehensive_tests.py`)
- **Purpose**: Orchestrates all tests and provides detailed reporting
- **Coverage**: Dependency checking, test execution, comprehensive reporting
- **Requirements**: All dependencies for both test types
- **Duration**: ~3-6 minutes

## 🚀 Quick Start

### Option 1: Run All Tests (Recommended)
```bash
cd "C:/Users/kvs/Downloads/boutique-sync-view-main/boutique-sync-view-main"
python run_comprehensive_tests.py
```

### Option 2: Run Individual Tests
```bash
# Backend API tests only
python test_image_upload.py

# End-to-end tests only (requires servers running)
python test_image_upload_e2e.py
```

## 📋 Prerequisites

### Required Dependencies
```bash
pip install requests selenium Pillow
```

### ChromeDriver Setup
1. Download ChromeDriver from: https://chromedriver.chromium.org/
2. Add ChromeDriver to your system PATH
3. Ensure Chrome browser is installed

### Server Requirements
- **Backend**: FastAPI server on port 8000
- **Frontend**: Vite dev server on port 5173 (default)

## 🔧 Test Execution Details

### Backend API Test Flow
1. **Health Check**: Verifies API connectivity
2. **Image Creation**: Creates a test JPEG image
3. **Image Upload**: Tests `/upload-image/` endpoint
4. **Work Order Creation**: Creates order with image attachment
5. **Image Retrieval**: Verifies image accessibility
6. **Cleanup**: Removes test files

### End-to-End Test Flow
1. **Environment Setup**: Creates test image, initializes browser
2. **Server Startup**: Starts backend and frontend servers if needed
3. **Backend Validation**: Runs API tests first
4. **UI Navigation**: Opens browser, navigates to Create Order page
5. **Form Interaction**: Fills out order form fields
6. **Image Upload**: Uploads test image through UI
7. **Order Submission**: Submits complete order form
8. **Verification**: Checks Orders page for "View Image" button
9. **Image Display**: Tests image viewing functionality
10. **Cleanup**: Closes browser, removes test files

## 📊 Test Results Interpretation

### Success Indicators
- ✅ All API endpoints responding correctly
- ✅ Image upload and validation working
- ✅ Database integration functional
- ✅ Frontend UI components working
- ✅ End-to-end workflow complete
- ✅ Image display functionality working

### Common Issues and Solutions

#### Backend Connection Failed
```
❌ Cannot connect to API: HTTPConnectionPool...
```
**Solution**: Start the backend server:
```bash
cd "C:/Users/kvs/Downloads/boutique-sync-view-main/boutique-sync-view-main"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Frontend Connection Failed
```
❌ Frontend server failed to start within timeout
```
**Solution**: Start the frontend server:
```bash
cd "C:/Users/kvs/Downloads/boutique-sync-view-main/boutique-sync-view-main"
npm run dev
```

#### ChromeDriver Issues
```
❌ Failed to initialize Chrome WebDriver
```
**Solutions**:
1. Install ChromeDriver and add to PATH
2. Update Chrome browser to latest version
3. Ensure ChromeDriver version matches Chrome version

#### Missing Dependencies
```
❌ Missing dependency: selenium
```
**Solution**: Install required packages:
```bash
pip install requests selenium Pillow
```

## 🎯 Manual Testing Checklist

If automated tests fail, use this manual checklist:

### Backend Manual Test
1. Start backend: `python -m uvicorn app.main:app --port 8000`
2. Open: http://localhost:8000/docs
3. Test `/upload-image/` endpoint with a sample image
4. Verify image appears in `/uploads/` directory
5. Test work order creation with `image_path`

### Frontend Manual Test
1. Start frontend: `npm run dev`
2. Open: http://localhost:5173
3. Navigate to Create Order page
4. Fill out form and upload an image
5. Submit order
6. Go to Orders page
7. Verify "View Image" button appears
8. Click button to view image

## 📁 Test Files and Artifacts

### Generated Files
- `test_image.jpg` - Temporary test image (auto-deleted)
- `boutique_test_image.jpg` - E2E test image (auto-deleted)
- `/uploads/order_image_*.jpg` - Uploaded images (persistent)

### Log Files
- Test output is displayed in console
- Server logs available in respective terminal windows

## 🔍 Debugging Tips

### Enable Verbose Logging
Add debug prints to test files for more detailed output.

### Browser Debugging
Comment out headless mode in `test_image_upload_e2e.py`:
```python
# chrome_options.add_argument("--headless")  # Comment this line
```

### Network Debugging
Use browser developer tools to inspect network requests during manual testing.

### Database Debugging
Check SQLite database file for uploaded image paths:
```bash
sqlite3 work_orders.db
.tables
SELECT * FROM work_orders WHERE image_path IS NOT NULL;
```

## 🚀 Production Deployment

After all tests pass:

1. **Backend Deployment**: Ensure `/uploads/` directory exists and is writable
2. **Frontend Deployment**: Update API base URL in production build
3. **File Storage**: Consider cloud storage for production (AWS S3, etc.)
4. **Security**: Implement proper file validation and virus scanning
5. **Monitoring**: Set up logging for file upload operations

## 📞 Support

If tests continue to fail:

1. Check all prerequisites are met
2. Verify server configurations
3. Review error messages carefully
4. Test individual components manually
5. Check network connectivity and firewall settings

## 🎉 Success Criteria

The image upload feature is ready for production when:
- ✅ All automated tests pass
- ✅ Manual testing confirms functionality
- ✅ Images upload and display correctly
- ✅ Error handling works properly
- ✅ Performance is acceptable
- ✅ Security validations are in place

---

**Last Updated**: September 18, 2025
**Version**: 1.0.0
**Author**: Boutique Sync View Development Team
