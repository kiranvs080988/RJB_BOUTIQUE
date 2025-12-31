import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  ShoppingBag,
  Clock,
  AlertCircle,
  CheckCircle,
  Calendar,
  TrendingUp,
  Plus,
  ArrowRight,
  Sparkles,
  DollarSign,
  Package
} from "lucide-react";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import { apiService, DashboardSummary, WorkOrder } from "@/services/api";
import { useToast } from "@/hooks/use-toast";
import { Link } from "react-router-dom";

const Dashboard = () => {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [recentOrders, setRecentOrders] = useState<WorkOrder[]>([]);
  const [priorityOrders, setPriorityOrders] = useState<WorkOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const { toast } = useToast();

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [summaryData, allOrders, priorityData] = await Promise.all([
        apiService.getDashboardSummary(),
        apiService.getAllWorkOrders(),
        apiService.getPriorityOrders('asc')
      ]);

      console.log('Dashboard Component Summary Data:', summaryData);
      setSummary(summaryData);
      setRecentOrders(allOrders.slice(0, 5));
      setPriorityOrders(priorityData.slice(0, 5));
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast({
        title: "Error",
        description: "Failed to load dashboard data",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Order Placed': return 'bg-blue-500/10 text-blue-600 border-blue-500/20';
      case 'Started': return 'bg-yellow-500/10 text-yellow-600 border-yellow-500/20';
      case 'Finished': return 'bg-green-500/10 text-green-600 border-green-500/20';
      case 'Delivered - Fully Paid': return 'bg-emerald-500/10 text-emerald-600 border-emerald-500/20';
      case 'Delivered – Payment Pending': return 'bg-orange-500/10 text-orange-600 border-orange-500/20';
      default: return 'bg-gray-500/10 text-gray-600 border-gray-500/20';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-purple-50 to-pink-50">
        <Header />
        <main className="container mx-auto px-4 py-8">
          <div className="flex items-center justify-center h-96">
            <div className="text-center space-y-4">
              <div className="relative">
                <div className="w-20 h-20 border-4 border-purple-200 border-t-purple-600 rounded-full animate-spin mx-auto"></div>
                <Sparkles className="w-8 h-8 text-purple-600 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
              </div>
              <p className="text-lg font-medium text-gray-600">Loading your dashboard...</p>
            </div>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-purple-50 to-pink-50">
      <Header />

      <main className="container mx-auto px-4 py-8 space-y-8">
        {/* Page Header with Gradient */}
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-purple-600 via-pink-500 to-orange-400 p-8 lg:p-12 shadow-2xl">
          <div className="absolute inset-0 bg-white/10 backdrop-blur-sm"></div>
          <div className="relative flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 rounded-full bg-white/20 backdrop-blur-sm flex items-center justify-center">
                  <Sparkles className="w-6 h-6 text-yellow-300" />
                </div>
                <h1 className="text-4xl lg:text-5xl font-bold text-white">
                  Dashboard
                </h1>
              </div>
              <p className="text-lg text-white/90">
                Welcome back! Here's what's happening with your boutique today.
              </p>
            </div>
            <Link to="/create-order">
              <Button className="h-14 px-8 bg-white text-purple-600 hover:bg-white/90 font-semibold text-lg rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:scale-105">
                <Plus className="w-5 h-5 mr-2" />
                New Order
              </Button>
            </Link>
          </div>
        </div>

        {/* Stats Grid with Modern Cards */}
        {summary && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Total Orders */}
            <div className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-blue-500 to-cyan-500 p-6 shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:scale-105 cursor-pointer">
              <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -mr-16 -mt-16"></div>
              <div className="relative">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 rounded-xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
                    <ShoppingBag className="h-6 w-6 text-white" />
                  </div>
                  <ArrowRight className="w-5 h-5 text-white/60 group-hover:text-white group-hover:translate-x-1 transition-all" />
                </div>
                <p className="text-white/80 text-sm font-medium mb-1">Total Orders</p>
                <p className="text-4xl font-bold text-white">{summary.total_work_orders}</p>
              </div>
            </div>

            {/* Active Orders */}
            <div className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-purple-500 to-pink-500 p-6 shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:scale-105 cursor-pointer">
              <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -mr-16 -mt-16"></div>
              <div className="relative">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 rounded-xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
                    <TrendingUp className="h-6 w-6 text-white" />
                  </div>
                  <ArrowRight className="w-5 h-5 text-white/60 group-hover:text-white group-hover:translate-x-1 transition-all" />
                </div>
                <p className="text-white/80 text-sm font-medium mb-1">Active Orders</p>
                <p className="text-4xl font-bold text-white">{summary.active_work_orders}</p>
              </div>
            </div>

            {/* Overdue Orders */}
            <div className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-red-500 to-pink-500 p-6 shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:scale-105 cursor-pointer">
              <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -mr-16 -mt-16"></div>
              <div className="relative">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 rounded-xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
                    <AlertCircle className="h-6 w-6 text-white" />
                  </div>
                  <ArrowRight className="w-5 h-5 text-white/60 group-hover:text-white group-hover:translate-x-1 transition-all" />
                </div>
                <p className="text-white/80 text-sm font-medium mb-1">Overdue Orders</p>
                <p className="text-4xl font-bold text-white">{summary.overdue_work_orders}</p>
              </div>
            </div>

            {/* Due in 1 Day */}
            <div className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-orange-500 to-yellow-500 p-6 shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:scale-105 cursor-pointer">
              <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -mr-16 -mt-16"></div>
              <div className="relative">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 rounded-xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
                    <Clock className="h-6 w-6 text-white" />
                  </div>
                  <ArrowRight className="w-5 h-5 text-white/60 group-hover:text-white group-hover:translate-x-1 transition-all" />
                </div>
                <p className="text-white/80 text-sm font-medium mb-1">Due in 1 Day</p>
                <p className="text-4xl font-bold text-white">{summary.orders_due_in_one_day}</p>
              </div>
            </div>
          </div>
        )}

        {/* Revenue Metrics */}
        {summary && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-xl rounded-2xl overflow-hidden">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-green-400 to-emerald-500 flex items-center justify-center">
                    <DollarSign className="h-7 w-7 text-white" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-600">Total Revenue</p>
                    <p className="text-3xl font-bold bg-gradient-to-r from-green-600 to-emerald-600 bg-clip-text text-transparent">
                      ₹{summary.total_revenue.toLocaleString()}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-xl rounded-2xl overflow-hidden">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-orange-400 to-red-500 flex items-center justify-center">
                    <Clock className="h-7 w-7 text-white" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-600">Pending Payments</p>
                    <p className="text-3xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent">
                      ₹{summary.pending_payments.toLocaleString()}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-xl rounded-2xl overflow-hidden">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-purple-400 to-pink-500 flex items-center justify-center">
                    <CheckCircle className="h-7 w-7 text-white" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-600">Completed</p>
                    <p className="text-3xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                      {summary.completed_orders}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Orders Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Recent Orders */}
          <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-xl rounded-2xl overflow-hidden">
            <CardHeader className="bg-gradient-to-r from-purple-500/10 to-pink-500/10 border-b border-purple-200/50">
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
                    <Clock className="h-5 w-5 text-white" />
                  </div>
                  <span className="text-2xl">Recent Orders</span>
                </div>
                <Badge className="bg-purple-100 text-purple-700 border-0">
                  {recentOrders.length}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-6">
              <div className="space-y-3">
                {recentOrders.map((order, index) => (
                  <div
                    key={order.id}
                    className="group relative overflow-hidden p-5 bg-gradient-to-r from-white to-purple-50/50 rounded-xl border border-purple-100 hover:border-purple-300 hover:shadow-lg transition-all duration-300 cursor-pointer"
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center text-white font-bold text-sm">
                            {order.id}
                          </div>
                          <p className="font-semibold text-gray-900">{order.client?.name}</p>
                        </div>
                        <div className="flex items-center gap-4 text-sm text-gray-600">
                          <span className="flex items-center gap-1">
                            <Calendar className="h-3 w-3" />
                            {new Date(order.expected_delivery_date).toLocaleDateString()}
                          </span>
                          <span className="flex items-center gap-1">
                            <DollarSign className="h-3 w-3" />
                            ₹{order.total}
                          </span>
                        </div>
                      </div>
                      <Badge className={`${getStatusColor(order.status)} border px-3 py-1 font-medium`}>
                        {order.status}
                      </Badge>
                    </div>
                  </div>
                ))}
                {recentOrders.length === 0 && (
                  <div className="text-center py-12">
                    <Package className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500 font-medium">No recent orders</p>
                    <p className="text-gray-400 text-sm mt-1">Create your first order to get started</p>
                  </div>
                )}
              </div>
              <Link to="/orders" className="block mt-6">
                <Button variant="outline" className="w-full h-12 rounded-xl border-2 border-purple-200 hover:border-purple-400 hover:bg-purple-50 transition-all group">
                  View All Orders
                  <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
                </Button>
              </Link>
            </CardContent>
          </Card>

          {/* Priority Orders */}
          <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-xl rounded-2xl overflow-hidden">
            <CardHeader className="bg-gradient-to-r from-orange-500/10 to-red-500/10 border-b border-orange-200/50">
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center">
                    <AlertCircle className="h-5 w-5 text-white" />
                  </div>
                  <span className="text-2xl">Priority Orders</span>
                </div>
                <Badge className="bg-orange-100 text-orange-700 border-0">
                  {priorityOrders.length}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-6">
              <div className="space-y-3">
                {priorityOrders.map((order, index) => (
                  <div
                    key={order.id}
                    className="group relative overflow-hidden p-5 bg-gradient-to-r from-white to-orange-50/50 rounded-xl border border-orange-100 hover:border-orange-300 hover:shadow-lg transition-all duration-300 cursor-pointer"
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-bold text-sm">
                            {order.id}
                          </div>
                          <p className="font-semibold text-gray-900">{order.client?.name}</p>
                          {order.is_overdue && (
                            <Badge className="bg-red-500 text-white text-xs border-0 animate-pulse">
                              URGENT
                            </Badge>
                          )}
                        </div>
                        <div className="flex items-center gap-2">
                          <Calendar className="h-3 w-3 text-gray-500" />
                          <p className="text-sm text-gray-600">
                            {new Date(order.expected_delivery_date).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                      <Badge className={`${getStatusColor(order.status)} border px-3 py-1 font-medium`}>
                        {order.status}
                      </Badge>
                    </div>
                  </div>
                ))}
                {priorityOrders.length === 0 && (
                  <div className="text-center py-12">
                    <AlertCircle className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500 font-medium">No priority orders</p>
                    <p className="text-gray-400 text-sm mt-1">All caught up! Great work.</p>
                  </div>
                )}
              </div>
              <Link to="/orders?filter=priority" className="block mt-6">
                <Button variant="outline" className="w-full h-12 rounded-xl border-2 border-orange-200 hover:border-orange-400 hover:bg-orange-50 transition-all group">
                  View Priority Orders
                  <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Link to="/create-order">
            <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-lg hover:shadow-2xl rounded-2xl overflow-hidden transition-all duration-300 transform hover:scale-105 cursor-pointer group">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-blue-400 to-cyan-500 flex items-center justify-center group-hover:scale-110 transition-transform">
                    <Plus className="h-7 w-7 text-white" />
                  </div>
                  <div>
                    <p className="font-semibold text-gray-900">Create Order</p>
                    <p className="text-sm text-gray-600">Add new work order</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </Link>

          <Link to="/orders">
            <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-lg hover:shadow-2xl rounded-2xl overflow-hidden transition-all duration-300 transform hover:scale-105 cursor-pointer group">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-purple-400 to-pink-500 flex items-center justify-center group-hover:scale-110 transition-transform">
                    <ShoppingBag className="h-7 w-7 text-white" />
                  </div>
                  <div>
                    <p className="font-semibold text-gray-900">All Orders</p>
                    <p className="text-sm text-gray-600">View & manage orders</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </Link>

          <Link to="/orders?filter=priority">
            <Card className="border-0 bg-white/60 backdrop-blur-xl shadow-lg hover:shadow-2xl rounded-2xl overflow-hidden transition-all duration-300 transform hover:scale-105 cursor-pointer group">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-orange-400 to-red-500 flex items-center justify-center group-hover:scale-110 transition-transform">
                    <AlertCircle className="h-7 w-7 text-white" />
                  </div>
                  <div>
                    <p className="font-semibold text-gray-900">Priority View</p>
                    <p className="text-sm text-gray-600">Urgent orders only</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </Link>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default Dashboard;
