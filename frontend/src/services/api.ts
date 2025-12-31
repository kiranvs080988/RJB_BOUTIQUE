const API_BASE_URL = 'http://localhost:8000';

// Types for the API responses
export interface Client {
  id?: number;
  name: string;
  mobile_number: string;
  email?: string;
  address?: string;
  created_at?: string;
  updated_at?: string;
}

export interface PaymentHistory {
  id: number;
  note: string;
  created_at: string;
}

export interface WorkOrder {
  id?: number;
  client_id: number;
  client?: Client;
  order_date?: string;
  expected_delivery_date: string;
  actual_delivery_date?: string;
  status: 'Order Placed' | 'Started' | 'Finished' | 'Delivered - Fully Paid' | 'Delivered – Payment Pending';
  description?: string;
  notes?: string;
  image_path?: string;
  total: number;
  paid: number;
  due_cleared?: boolean;
  is_overdue?: boolean;
  due_in_one_day?: boolean;
  is_active?: boolean;
  remaining_amount?: number;
  created_at?: string;
  updated_at?: string;
  payment_history: PaymentHistory[];
}

export interface CreateWorkOrderRequest {
  client_id?: number;
  client_name?: string;
  client_mobile?: string;
  client_email?: string;
  client_address?: string;
  expected_delivery_date: string;
  description?: string;
  notes?: string;
  image_path?: string;
  total?: number;
  paid?: number;
  due_cleared?: boolean;
  status?: 'Order Placed' | 'Started' | 'Finished' | 'Delivered - Fully Paid' | 'Delivered – Payment Pending';
}

export interface DashboardSummary {
  total_work_orders: number;
  active_work_orders: number;
  overdue_work_orders: number;
  orders_due_in_one_day: number;
  total_revenue: number;
  pending_payments: number;
  completed_orders: number;
}

// API service class
class ApiService {
  // Work Orders
  async createWorkOrder(data: CreateWorkOrderRequest): Promise<WorkOrder> {
    const response = await fetch(`${API_BASE_URL}/work-orders/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to create work order');
    return response.json();
  }

  async getAllWorkOrders(): Promise<WorkOrder[]> {
    const response = await fetch(`${API_BASE_URL}/work-orders/`);
    if (!response.ok) throw new Error('Failed to fetch work orders');
    return response.json();
  }

  async getWorkOrder(id: number): Promise<WorkOrder> {
    const response = await fetch(`${API_BASE_URL}/work-orders/${id}`);
    if (!response.ok) throw new Error('Failed to fetch work order');
    return response.json();
  }

  async updateWorkOrder(id: number, data: Partial<WorkOrder>): Promise<WorkOrder> {
    const response = await fetch(`${API_BASE_URL}/work-orders/${id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to update work order');
    return response.json();
  }

  async deleteWorkOrder(id: number): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/work-orders/${id}`, {
      method: 'DELETE',
    });
    if (!response.ok) throw new Error('Failed to delete work order');
  }

  async getPriorityOrders(sortOrder: 'asc' | 'desc' = 'asc'): Promise<WorkOrder[]> {
    const response = await fetch(`${API_BASE_URL}/work-orders/priority/list?sort_order=${sortOrder}`);
    if (!response.ok) throw new Error('Failed to fetch priority orders');
    const result = await response.json();
    return result.work_orders || result;
  }

  async filterOrders(params: {
    delivery_date?: string;
    delivery_window_start?: string;
    delivery_window_end?: string;
    overdue_only?: boolean;
  }): Promise<WorkOrder[]> {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined) {
        searchParams.append(key, value.toString());
      }
    });
    
    const response = await fetch(`${API_BASE_URL}/work-orders/filter/advanced?${searchParams}`);
    if (!response.ok) throw new Error('Failed to filter orders');
    return response.json();
  }

  // Clients
  async createClient(client: Omit<Client, 'id'>): Promise<Client> {
    const response = await fetch(`${API_BASE_URL}/clients/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(client),
    });
    if (!response.ok) throw new Error('Failed to create client');
    return response.json();
  }

  async getAllClients(): Promise<Client[]> {
    const response = await fetch(`${API_BASE_URL}/clients/`);
    if (!response.ok) throw new Error('Failed to fetch clients');
    return response.json();
  }

  async getClientSummary(clientId: number): Promise<{ client: Client; work_orders: WorkOrder[] }> {
    const response = await fetch(`${API_BASE_URL}/clients/summary/${clientId}`);
    if (!response.ok) throw new Error('Failed to fetch client summary');
    return response.json();
  }

  async getClientSummaryByMobile(mobile: string): Promise<{ client: Client; work_orders: WorkOrder[] }> {
    const response = await fetch(`${API_BASE_URL}/clients/summary/mobile/${mobile}`);
    if (!response.ok) throw new Error('Failed to fetch client summary');
    return response.json();
  }

  // Dashboard
  async getDashboardSummary(): Promise<DashboardSummary> {
    const response = await fetch(`${API_BASE_URL}/dashboard/summary`);
    if (!response.ok) throw new Error('Failed to fetch dashboard summary');
    return response.json();
  }

  // File Upload
  async uploadImage(file: File): Promise<{ success: boolean; image_path: string; filename: string }> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/upload-image/`, {
      method: 'POST',
      body: formData,
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to upload image');
    }
    
    return response.json();
  }

  async deleteImage(filename: string): Promise<{ success: boolean; message: string }> {
    const response = await fetch(`${API_BASE_URL}/image/${filename}`, {
      method: 'DELETE',
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete image');
    }
    
    return response.json();
  }

  getImageUrl(imagePath: string): string {
    if (!imagePath) return '';
    // If imagePath already includes the base URL, return as is
    if (imagePath.startsWith('http')) return imagePath;
    // If imagePath starts with /uploads/, construct full URL
    if (imagePath.startsWith('/uploads/')) return `${API_BASE_URL}${imagePath}`;
    // Otherwise, assume it's just a filename
    return `${API_BASE_URL}/uploads/${imagePath}`;
  }
}

export const apiService = new ApiService();
