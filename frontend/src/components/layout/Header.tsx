import { useState } from "react";
import { Link } from "react-router-dom";
import { Search, ShoppingBag, User, Menu, X, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import Logo from "@/components/ui/logo";
import { useUser } from "@/contexts/UserContext";
import api from "@/services/api";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const Header = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { user } = useUser();

  const handleLogout = async () => {
    try {
      await api.logout();
      // Force page reload to reset auth state
      window.location.reload();
    } catch (error) {
      console.error('Logout error:', error);
      // Even if logout fails, clear session_id and reload to reset state
      localStorage.removeItem('session_id');
      window.location.reload();
    }
  };

  return (
    <header className="sticky top-0 z-50 bg-background/95 backdrop-blur-sm border-b border-border shadow-soft">
      <div className="container-fluid mx-auto px-4">
        <div className="flex items-center justify-between h-64">
          <div className="flex-1">
            <img src="/revathy-2.jpg" alt="Revathy" className="h-48 w-48 rounded-full border-4 border-yellow-400 p-2" />
          </div>
          {/* Logo */}
          <div className="flex-1 flex justify-center">
            <Link to="/">
              <Logo className="w-48 h-48 text-primary" />
            </Link>
          </div>

          {/* Desktop Navigation */}
          <nav className="flex-1 hidden md:flex items-center space-x-4 justify-end">
            <Button asChild size="lg" style={{ backgroundColor: '#FFD700' }}>
              <Link to="/dashboard" className="text-lg text-black">Dashboard</Link>
            </Button>
            <Button asChild size="lg" style={{ backgroundColor: '#FFD700' }}>
              <Link to="/orders" className="text-lg text-black">Work Orders</Link>
            </Button>
            <Button asChild size="lg" style={{ backgroundColor: '#FFD700' }}>
              <Link to="/create-order" className="text-lg text-black">New Order</Link>
            </Button>

            {/* User Dropdown */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon" className="ml-2">
                  <User className="w-5 h-5" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>
                  {user ? `${user.first_name} ${user.last_name}` : 'My Account'}
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={handleLogout} className="text-red-600 cursor-pointer">
                  <LogOut className="mr-2 h-4 w-4" />
                  <span>Logout</span>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </nav>

          {/* Mobile Menu Button */}
          <Button
            variant="ghost"
            size="icon"
            className="md:hidden"
            onClick={() => setIsMenuOpen(!isMenuOpen)}
          >
            {isMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </Button>
        </div>

        {/* Mobile Menu */}
        {isMenuOpen && (
          <div className="md:hidden py-4 border-t border-border animate-slide-in">
            <div className="space-y-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground w-4 h-4" />
                <Input 
                  placeholder="Search orders..." 
                  className="pl-10 bg-muted/50 border-border"
                />
              </div>
              <nav className="flex flex-col space-y-4">
                <Link 
                  to="/dashboard" 
                  className="text-foreground hover:text-secondary transition-colors duration-200"
                  onClick={() => setIsMenuOpen(false)}
                >
                  Dashboard
                </Link>
                <Link 
                  to="/orders" 
                  className="text-foreground hover:text-secondary transition-colors duration-200"
                  onClick={() => setIsMenuOpen(false)}
                >
                  Work Orders
                </Link>
                <Link 
                  to="/create-order" 
                  className="text-foreground hover:text-secondary transition-colors duration-200"
                  onClick={() => setIsMenuOpen(false)}
                >
                  New Order
                </Link>
              </nav>
              <div className="flex items-center justify-between pt-4 border-t border-border">
                <div className="flex items-center space-x-2">
                  <User className="w-5 h-5" />
                  <span className="text-sm">{user ? `${user.first_name} ${user.last_name}` : 'Account'}</span>
                </div>
                <Button variant="ghost" size="sm" onClick={handleLogout} className="text-red-600">
                  <LogOut className="mr-2 h-4 w-4" />
                  <span>Logout</span>
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;
