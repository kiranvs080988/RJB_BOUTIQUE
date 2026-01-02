"""
Pydantic schemas for request and response models in the Boutique Work Orders system.
"""

from pydantic import BaseModel, validator, Field, model_validator, field_validator
from datetime import datetime
from typing import Optional, List, Union
from app.models import OrderStatus
import re

# Base schemas
class ClientBase(BaseModel):
    """Base schema for client data"""
    name: str = Field(..., min_length=1, max_length=100, description="Client's full name")
    mobile_number: str = Field(..., pattern=r'^\d{10}$', description="10-digit mobile number")
    email: Optional[str] = Field(None, description="Client's email address (optional)")
    address: Optional[str] = Field(None, max_length=500, description="Client's address")

class ClientCreate(ClientBase):
    """Schema for creating a new client"""
    pass

class ClientUpdate(BaseModel):
    """Schema for updating client information"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    mobile_number: Optional[str] = Field(None, pattern=r'^\d{10}$')
    email: Optional[str] = None
    address: Optional[str] = Field(None, max_length=500)

class Client(ClientBase):
    """Schema for client response"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

# Payment History schemas
class PaymentHistoryBase(BaseModel):
    """Base schema for payment history"""
    note: str

class PaymentHistoryCreate(PaymentHistoryBase):
    """Schema for creating a new payment history entry"""
    pass

class PaymentHistory(PaymentHistoryBase):
    """Schema for payment history response"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Work Order schemas
class WorkOrderBase(BaseModel):
    """Base schema for work order data"""
    expected_delivery_date: datetime = Field(..., description="Expected delivery date and time")
    description: Optional[str] = Field(None, max_length=1000, description="Order description")
    notes: Optional[str] = Field(None, max_length=1000, description="Additional notes")
    image_path: Optional[str] = Field(None, max_length=500, description="Path to uploaded image file")
    status: OrderStatus = Field(OrderStatus.ORDER_PLACED, description="Current order status")
    total: float = Field(0.0, ge=0, description="Total amount for the order")
    paid: float = Field(0.0, ge=0, description="Amount paid by the client")
    due_cleared: bool = Field(False, description="Whether all dues are cleared")

class WorkOrderCreate(WorkOrderBase):
    """Schema for creating a new work order"""
    client_id: Optional[int] = Field(None, description="Existing client ID (if client exists)")
    # Client information (if creating new client)
    client_name: Optional[str] = Field(None, min_length=1, max_length=100)
    client_mobile: Optional[str] = Field(None, pattern=r'^\d{10}$')
    client_email: Optional[str] = None
    client_address: Optional[str] = Field(None, max_length=500)

    @model_validator(mode='after')
    def validate_client_info(self):
        """Ensure either client_id or client details are provided"""
        if self.client_id is None:
            # Check if client details are provided
            if not self.client_name or not self.client_mobile:
                raise ValueError('Either client_id or both client_name and client_mobile must be provided')
        return self

class WorkOrderUpdate(BaseModel):
    """Schema for updating work order information"""
    expected_delivery_date: Optional[Union[datetime, str]] = None
    actual_delivery_date: Optional[Union[datetime, str]] = None
    description: Optional[str] = Field(None, max_length=1000)
    notes: Optional[str] = Field(None, max_length=1000)
    image_path: Optional[str] = Field(None, max_length=500)
    status: Optional[Union[OrderStatus, str]] = None
    total: Optional[Union[float, str]] = Field(None)
    paid: Optional[Union[float, str]] = Field(None)
    due_cleared: Optional[Union[bool, str]] = None

    @field_validator('expected_delivery_date', 'actual_delivery_date', mode='before')
    @classmethod
    def parse_date(cls, v):
        """Parse date from various frontend formats"""
        if v is None or v == "":
            return None
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            # Handle simple date format (YYYY-MM-DD) from frontend
            if re.match(r'^\d{4}-\d{2}-\d{2}$', v):
                return datetime.strptime(v + 'T00:00:00', '%Y-%m-%dT%H:%M:%S')
            # Handle ISO format
            try:
                return datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                try:
                    return datetime.strptime(v, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    raise ValueError(f"Invalid date format: {v}")
        return v

    @field_validator('status', mode='before')
    @classmethod
    def parse_status(cls, v):
        """Parse status from string or enum"""
        if v is None or v == "":
            return None
        if isinstance(v, OrderStatus):
            return v
        if isinstance(v, str):
            # Handle string status from frontend
            try:
                return OrderStatus(v)
            except ValueError:
                raise ValueError(f"Invalid status: {v}")
        return v

    @field_validator('total', 'paid', mode='before')
    @classmethod
    def parse_float(cls, v):
        """Parse float from string or number"""
        if v is None or v == "":
            return None
        if isinstance(v, (int, float)):
            return float(v)
        if isinstance(v, str):
            try:
                parsed = float(v)
                if parsed < 0:
                    raise ValueError("Amount cannot be negative")
                return parsed
            except ValueError:
                raise ValueError(f"Invalid number format: {v}")
        return v

    @field_validator('due_cleared', mode='before')
    @classmethod
    def parse_bool(cls, v):
        """Parse boolean from string or boolean"""
        if v is None or v == "":
            return None
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            if v.lower() in ('true', '1', 'yes', 'on'):
                return True
            elif v.lower() in ('false', '0', 'no', 'off'):
                return False
            else:
                raise ValueError(f"Invalid boolean format: {v}")
        return v

    @model_validator(mode='after')
    def validate_no_null_status(self):
        """Ensure status is not None if provided"""
        if hasattr(self, 'status') and self.status is None and 'status' in self.model_fields_set:
            raise ValueError("Status cannot be null")
        return self

class WorkOrder(WorkOrderBase):
    """Schema for work order response"""
    id: int
    client_id: int
    order_date: datetime
    actual_delivery_date: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Computed properties
    is_overdue: bool
    due_in_one_day: bool
    is_active: bool
    remaining_amount: float
    display_status: str

    # Related client information
    client: Client
    payment_history: List[PaymentHistory] = []

    class Config:
        from_attributes = True

# Client summary schemas
class ClientSummary(BaseModel):
    """Schema for client summary with work orders"""
    client: Client
    work_orders: List[WorkOrder]
    total_orders: int
    active_orders: int
    completed_orders: int
    total_amount_due: float

# Dashboard schemas
class DashboardSummary(BaseModel):
    """Schema for dashboard summary statistics"""
    total_work_orders: int
    active_work_orders: int
    overdue_work_orders: int
    orders_due_in_one_day: int
    total_revenue: float
    pending_payments: float
    completed_orders: int

# Filter schemas
class WorkOrderFilter(BaseModel):
    """Schema for filtering work orders"""
    delivery_date: Optional[datetime] = Field(None, description="Filter by specific delivery date")
    delivery_window_start: Optional[datetime] = Field(None, description="Start of delivery window")
    delivery_window_end: Optional[datetime] = Field(None, description="End of delivery window")
    overdue_only: Optional[bool] = Field(False, description="Show only overdue orders")
    status: Optional[OrderStatus] = Field(None, description="Filter by order status")
    client_id: Optional[int] = Field(None, description="Filter by client ID")

# Response schemas
class MessageResponse(BaseModel):
    """Generic message response schema"""
    message: str
    success: bool = True

class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str
    detail: Optional[str] = None
    success: bool = False

# Priority list schema
class PriorityOrderResponse(BaseModel):
    """Schema for priority-sorted work orders"""
    work_orders: List[WorkOrder]
    sort_order: str
    total_count: int

# User authentication schemas
class UserSignIn(BaseModel):
    """Schema for user sign-in request"""
    email: str = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")

class User(BaseModel):
    """Schema for user response"""
    id: int
    first_name: str
    last_name: str
    email: str

    class Config:
        from_attributes = True
