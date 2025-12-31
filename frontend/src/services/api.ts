const API_BASE_URL = '/api';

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

export interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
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

// API Error class
class APIError extends Error {
  constructor(
    message: string,
    public status: number,
    public data?: any
  ) {
    super(message);
    this.name = 'APIError';
  }
}

// API service class with JWT authentication
class ApiService {
  private baseURL: string;

  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }

  /**
   * Core request method that handles authentication and errors
   */
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;

    // Get session_id from localStorage
    const sessionId = localStorage.getItem('session_id');

    const config: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        ...(sessionId && { 'session_id': sessionId }),
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);

      // Check for session_id in response headers and store it
      const responseSessionId = response.headers.get('session_id');
      if (responseSessionId) {
        localStorage.setItem('session_id', responseSessionId);
      }

      if (!response.ok) {
        // Handle 401 Unauthorized - redirect to home page (except for whoami API)
        if (response.status === 401 && !endpoint.includes('/whoami')) {
          localStorage.removeItem('session_id');
          window.location.href = '/';
          throw new APIError('Unauthorized', 401);
        }

        const errorData = await response.json().catch(() => null);
        throw new APIError(
          errorData?.detail || `HTTP ${response.status}: ${response.statusText}`,
          response.status,
          errorData
        );
      }

      // Handle 204 No Content responses
      if (response.status === 204) {
        return undefined as any;
      }

      const text = await response.text();
      return text ? JSON.parse(text) : undefined;
    } catch (error) {
      if (error instanceof APIError) {
        throw error;
      }
      throw new APIError('Network error occurred', 0, error);
    }
  }

  // Authentication Methods
  async signIn(email: string, password: string): Promise<User> {
    return this.request<User>('/users/signin', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  }

  async whoAmI(): Promise<User> {
    return this.request<User>('/users/whoami');
  }

  async logout(): Promise<void> {
    try {
      await this.request<void>('/users/logout', {
        method: 'POST',
      });
    } finally {
      // Always clear session_id from localStorage
      localStorage.removeItem('session_id');
    }
  }

  // Work Orders
  async createWorkOrder(data: CreateWorkOrderRequest): Promise<WorkOrder> {
    return this.request<WorkOrder>('/work-orders/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getAllWorkOrders(): Promise<WorkOrder[]> {
    return this.request<WorkOrder[]>('/work-orders/');
  }

  async getWorkOrder(id: number): Promise<WorkOrder> {
    return this.request<WorkOrder>(`/work-orders/${id}`);
  }

  async updateWorkOrder(id: number, data: Partial<WorkOrder>): Promise<WorkOrder> {
    return this.request<WorkOrder>(`/work-orders/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteWorkOrder(id: number): Promise<void> {
    return this.request<void>(`/work-orders/${id}`, {
      method: 'DELETE',
    });
  }

  async getPriorityOrders(sortOrder: 'asc' | 'desc' = 'asc'): Promise<WorkOrder[]> {
    const result = await this.request<any>(`/work-orders/priority/list?sort_order=${sortOrder}`);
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

    return this.request<WorkOrder[]>(`/work-orders/filter/advanced?${searchParams}`);
  }

  // Clients
  async createClient(client: Omit<Client, 'id'>): Promise<Client> {
    return this.request<Client>('/clients/', {
      method: 'POST',
      body: JSON.stringify(client),
    });
  }

  async getAllClients(): Promise<Client[]> {
    return this.request<Client[]>('/clients/');
  }

  async getClientSummary(clientId: number): Promise<{ client: Client; work_orders: WorkOrder[] }> {
    return this.request<{ client: Client; work_orders: WorkOrder[] }>(`/clients/summary/${clientId}`);
  }

  async getClientSummaryByMobile(mobile: string): Promise<{ client: Client; work_orders: WorkOrder[] }> {
    return this.request<{ client: Client; work_orders: WorkOrder[] }>(`/clients/summary/mobile/${mobile}`);
  }

  // Dashboard
  async getDashboardSummary(): Promise<DashboardSummary> {
    return this.request<DashboardSummary>('/dashboard/summary');
  }

  // File Upload
  async uploadImage(file: File): Promise<{ success: boolean; image_path: string; filename: string }> {
    const formData = new FormData();
    formData.append('file', file);

    // Get session_id from localStorage
    const sessionId = localStorage.getItem('session_id');

    const response = await fetch(`${this.baseURL}/upload-image/`, {
      method: 'POST',
      headers: {
        ...(sessionId && { 'session_id': sessionId }),
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to upload image');
    }

    return response.json();
  }

  async deleteImage(filename: string): Promise<{ success: boolean; message: string }> {
    return this.request<{ success: boolean; message: string }>(`/image/${filename}`, {
      method: 'DELETE',
    });
  }

  getImageUrl(imagePath: string): string {
    if (!imagePath) return '';
    // If imagePath already includes the base URL, return as is
    if (imagePath.startsWith('http')) return imagePath;
    // If imagePath starts with /uploads/, construct full URL
    if (imagePath.startsWith('/uploads/')) return `${this.baseURL}${imagePath}`;
    // Otherwise, assume it's just a filename
    return `${this.baseURL}/uploads/${imagePath}`;
  }
}

// Export singleton instance
const api = new ApiService(API_BASE_URL);
export default api;

// Also export as apiService for backward compatibility
export const apiService = api;
