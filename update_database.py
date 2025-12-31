#!/usr/bin/env python3
"""
Database migration script to add image_path column to work_orders table
"""

import sqlite3
import os
from pathlib import Path

def update_database():
    """Add image_path column to work_orders table if it doesn't exist"""
    
    # Database file path
    db_path = "boutique_orders_v2.db"
    
    print("Database Migration Script")
    print("=" * 40)
    
    # Check if database exists
    if not os.path.exists(db_path):
        print(f"Database file '{db_path}' not found.")
        print("Creating new database with updated schema...")
        
        # Import and create tables with current models
        from app.database import engine, Base
        from app.models import Client, WorkOrder
        
        Base.metadata.create_all(bind=engine)
        print("[OK] New database created with image_path column")
        return True
    
    print(f"Found existing database: {db_path}")
    
    # Connect to database
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if image_path column exists
        cursor.execute("PRAGMA table_info(work_orders)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'image_path' in columns:
            print("[OK] image_path column already exists")
            conn.close()
            return True
        
        print("Adding image_path column to work_orders table...")
        
        # Add the image_path column
        cursor.execute("""
            ALTER TABLE work_orders 
            ADD COLUMN image_path VARCHAR(500)
        """)
        
        conn.commit()
        print("[OK] Successfully added image_path column")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(work_orders)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'image_path' in columns:
            print("[OK] Migration completed successfully")
            success = True
        else:
            print("[ERROR] Failed to add image_path column")
            success = False
            
        conn.close()
        return success
        
    except Exception as e:
        print(f"[ERROR] Database migration failed: {e}")
        return False

def create_uploads_directory():
    """Create uploads directory if it doesn't exist"""
    uploads_dir = Path("uploads")
    if not uploads_dir.exists():
        uploads_dir.mkdir(parents=True, exist_ok=True)
        print(f"[OK] Created uploads directory: {uploads_dir.absolute()}")
    else:
        print(f"[OK] Uploads directory exists: {uploads_dir.absolute()}")

if __name__ == "__main__":
    print("Starting database migration...")
    
    # Update database schema
    db_success = update_database()
    
    # Create uploads directory
    create_uploads_directory()
    
    if db_success:
        print("\n" + "=" * 40)
        print("MIGRATION COMPLETED SUCCESSFULLY!")
        print("\nNext steps:")
        print("1. Restart the backend server")
        print("2. Run the image upload tests")
        print("3. Test the frontend image upload functionality")
    else:
        print("\n[ERROR] Migration failed. Please check the error messages above.")
        exit(1)
