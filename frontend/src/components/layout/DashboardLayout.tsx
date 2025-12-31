import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import {
  LayoutDashboard,
  ShoppingBag,
  Plus,
  LogOut,
  User
} from 'lucide-react';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useUser } from '@/contexts/UserContext';
import api from '@/services/api';

interface DashboardLayoutProps {
  children: ReactNode;
}

const DashboardLayout = ({ children }: DashboardLayoutProps) => {
  const location = useLocation();
  const { user } = useUser();

  const handleLogout = async () => {
    try {
      await api.logout();
      window.location.reload();
    } catch (error) {
      console.error('Logout error:', error);
      localStorage.removeItem('session_id');
      window.location.reload();
    }
  };

  const isActive = (path: string) => {
    return location.pathname === path;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Top Navigation Bar */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center">
                <span className="text-white font-bold text-lg">RJB</span>
              </div>
              <div>
                <h1 className="text-xl font-semibold text-gray-900">RJB Boutique</h1>
                <p className="text-xs text-gray-500">Work Order Management</p>
              </div>
            </div>

            {/* Navigation */}
            <nav className="hidden md:flex items-center gap-2">
              <Link to="/dashboard">
                <Button
                  variant={isActive('/dashboard') ? 'default' : 'ghost'}
                  className={isActive('/dashboard') ? 'bg-purple-600 hover:bg-purple-700' : ''}
                >
                  <LayoutDashboard className="w-4 h-4 mr-2" />
                  Dashboard
                </Button>
              </Link>
              <Link to="/orders">
                <Button
                  variant={isActive('/orders') ? 'default' : 'ghost'}
                  className={isActive('/orders') ? 'bg-purple-600 hover:bg-purple-700' : ''}
                >
                  <ShoppingBag className="w-4 h-4 mr-2" />
                  Orders
                </Button>
              </Link>
              <Link to="/create-order">
                <Button
                  variant={isActive('/create-order') ? 'default' : 'ghost'}
                  className={isActive('/create-order') ? 'bg-purple-600 hover:bg-purple-700' : ''}
                >
                  <Plus className="w-4 h-4 mr-2" />
                  New Order
                </Button>
              </Link>
            </nav>

            {/* User Menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-full bg-purple-100 flex items-center justify-center">
                    <User className="w-4 h-4 text-purple-600" />
                  </div>
                  <span className="hidden md:block text-sm font-medium">
                    {user ? `${user.first_name} ${user.last_name}` : 'Account'}
                  </span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>
                  {user && (
                    <div>
                      <p className="font-medium">{user.first_name} {user.last_name}</p>
                      <p className="text-xs text-gray-500 font-normal">{user.email}</p>
                    </div>
                  )}
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={handleLogout} className="text-red-600 cursor-pointer">
                  <LogOut className="mr-2 h-4 w-4" />
                  <span>Logout</span>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="p-6">
        {children}
      </main>
    </div>
  );
};

export default DashboardLayout;
