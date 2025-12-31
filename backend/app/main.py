"""
Main FastAPI application for the Boutique Work Orders Management System.
"""

from fastapi import FastAPI, Depends, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os
import shutil
from pathlib import Path

from app.database import create_tables, get_db
from app.routers import work_orders, clients, dashboard, admin, status, search, users
from app import crud, schemas, models
from app.auth import get_current_user

# Create FastAPI application
app = FastAPI(
    title="Revathy Jayanbabu Boutique Management System",
    description="""
    A comprehensive FastAPI backend for managing work orders in Revathy Jayanbabu Boutique.
    
    ## Features
    
    * **Client Management**: Store and manage client information with mobile number validation
    * **Work Order Management**: Create, edit, and track work orders with status progression
    * **Billing System**: Handle advance payments, estimates, and due amounts (in INR ₹)
    * **Priority Management**: Sort orders by delivery dates and urgency
    * **Advanced Filtering**: Query orders by date ranges, status, and client
    * **Dashboard Analytics**: Comprehensive business metrics and alerts
    
    ## API Sections
    
    * **Work Orders**: Complete CRUD operations and advanced querying
    * **Clients**: Client management and summary reports
    * **Dashboard**: Business analytics and summary statistics
    
    ## Status Workflow
    
    1. **Order Placed** → 2. **Started** → 3. **Finished** → 4. **Delivered - Fully Paid** / **Delivered – Payment Pending**
    
    ## Quick Start
    
    1. Create a client or use existing client ID
    2. Create work orders with delivery dates and billing info (amounts in INR ₹)
    3. Track progress through status updates
    4. Monitor dashboard for overdue orders and business metrics
    """,
    version="1.0.0",
    contact={
        "name": "Revathy Jayanbabu Boutique API",
        "email": "support@revathyjayanbabu.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("/opt/uploads")
UPLOAD_DIR.mkdir(exist_ok=True, parents=True)

# Mount static files for serving uploaded images
app.mount("/uploads", StaticFiles(directory="/opt/uploads"), name="uploads")

# Include routers
app.include_router(users.router)
app.include_router(work_orders.router)
app.include_router(clients.router)
app.include_router(dashboard.router)
app.include_router(admin.router)
app.include_router(status.router)
app.include_router(search.router)


@app.on_event("startup")
async def startup_event():
    """
    Initialize database on startup.
    """
    create_tables()



@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "message": "Welcome to Revathy Jayanbabu Boutique Management System API",
        "version": "1.0.0",
        "documentation": "/docs",
        "alternative_docs": "/redoc",
        "status": "active",
        "currency": "INR (₹)",
        "features": [
            "Client Management",
            "Work Order Tracking", 
            "Billing System (INR ₹)",
            "Priority Management",
            "Dashboard Analytics",
            "Advanced Filtering"
        ]
    }

@app.get("/health", tags=["health"])
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint to verify API and database connectivity.
    """
    try:
        # Test database connection
        client_count = db.query(models.Client).count()
        order_count = db.query(models.WorkOrder).count()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now(),
            "database": "connected",
            "clients_count": client_count,
            "orders_count": order_count
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": datetime.now(),
            "database": "disconnected",
            "error": str(e)
        }

@app.options("/{full_path:path}", tags=["cors"])
async def options_handler(full_path: str):
    """
    Handle OPTIONS requests for CORS preflight.
    """
    return {"message": "OK"}

# File upload endpoints
@app.post("/upload-image/", tags=["files"])
async def upload_image(
    file: UploadFile = File(...),
    current_user: schemas.User = Depends(get_current_user)
):
    """
    Upload an image file for work orders.
    Accepts JPG, JPEG, PNG files up to 10MB.
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/jpg", "image/png"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only JPG, JPEG, and PNG files are allowed."
        )
    
    # Validate file size (10MB limit)
    max_size = 10 * 1024 * 1024  # 10MB in bytes
    file_content = await file.read()
    if len(file_content) > max_size:
        raise HTTPException(
            status_code=400,
            detail="File size too large. Maximum size is 10MB."
        )
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_filename = f"order_image_{timestamp}.{file_extension}"
    file_path = UPLOAD_DIR / unique_filename
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
        
        # Return the relative path that can be stored in database
        relative_path = f"/uploads/{unique_filename}"
        return {
            "success": True,
            "message": "Image uploaded successfully",
            "image_path": relative_path,
            "filename": unique_filename
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )

@app.get("/image/{filename}", tags=["files"])
async def get_image(filename: str):
    """
    Retrieve an uploaded image file.
    """
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(
        path=file_path,
        media_type="image/jpeg",
        filename=filename
    )

@app.delete("/image/{filename}", tags=["files"])
async def delete_image(
    filename: str,
    current_user: schemas.User = Depends(get_current_user)
):
    """
    Delete an uploaded image file.
    """
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    try:
        os.remove(file_path)
        return {
            "success": True,
            "message": "Image deleted successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete file: {str(e)}"
        )

# Error handlers
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred",
            "status_code": 500
        }
    )
