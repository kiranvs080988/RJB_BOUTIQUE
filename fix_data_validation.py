"""
Script to fix data validation issues in the database.
This script will update any negative actual_amount values to 0.0.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import WorkOrder

def fix_negative_amounts():
    """Fix any negative actual_amount values in the database."""
    db = SessionLocal()
    try:
        # Find work orders with negative actual_amount
        negative_orders = db.query(WorkOrder).filter(WorkOrder.actual_amount < 0).all()
        
        print(f"Found {len(negative_orders)} work orders with negative actual_amount values")
        
        for order in negative_orders:
            print(f"Fixing Order ID {order.id}: actual_amount {order.actual_amount} -> 0.0")
            order.actual_amount = 0.0
        
        # Commit the changes
        db.commit()
        print("✅ All negative actual_amount values have been fixed!")
        
        # Verify the fix
        remaining_negative = db.query(WorkOrder).filter(WorkOrder.actual_amount < 0).count()
        print(f"Remaining negative values: {remaining_negative}")
        
    except Exception as e:
        print(f"❌ Error fixing data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    fix_negative_amounts()
