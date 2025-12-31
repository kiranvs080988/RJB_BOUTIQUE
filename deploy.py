#!/usr/bin/env python3
"""
Deployment script for Boutique Work Orders Management System
Combines both frontend and backend deployment
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def run_command(command, cwd=None, shell=True):
    """Run a command and return the result"""
    try:
        result = subprocess.run(
            command, 
            shell=shell, 
            cwd=cwd, 
            capture_output=True, 
            text=True,
            check=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    # Check Python
    success, output = run_command("python --version")
    if success:
        print(f"✅ Python: {output.strip()}")
    else:
        print("❌ Python not found")
        return False
    
    # Check Node.js
    success, output = run_command("node --version")
    if success:
        print(f"✅ Node.js: {output.strip()}")
    else:
        print("❌ Node.js not found")
        return False
    
    # Check npm
    success, output = run_command("npm --version")
    if success:
        print(f"✅ npm: {output.strip()}")
    else:
        print("❌ npm not found")
        return False
    
    return True

def setup_backend():
    """Setup Python backend"""
    print("\n🐍 Setting up Python backend...")
    
    # Install Python dependencies
    print("📦 Installing Python dependencies...")
    success, output = run_command("pip install -r requirements.txt")
    if not success:
        print(f"❌ Failed to install Python dependencies: {output}")
        return False
    
    print("✅ Python dependencies installed")
    return True

def setup_frontend():
    """Setup React frontend"""
    print("\n⚛️ Setting up React frontend...")
    
    # Install Node.js dependencies
    print("📦 Installing Node.js dependencies...")
    success, output = run_command("npm install")
    if not success:
        print(f"❌ Failed to install Node.js dependencies: {output}")
        return False
    
    print("✅ Node.js dependencies installed")
    return True

def create_production_build():
    """Create production build of frontend"""
    print("\n🏗️ Building frontend for production...")
    
    success, output = run_command("npm run build")
    if not success:
        print(f"❌ Failed to build frontend: {output}")
        return False
    
    print("✅ Frontend built successfully")
    return True

def create_startup_scripts():
    """Create startup scripts for different environments"""
    print("\n📝 Creating startup scripts...")
    
    # Development startup script
    dev_script = """@echo off
echo Starting Boutique Work Orders Management System (Development)
echo ============================================================

echo Starting backend server...
start "Backend Server" cmd /k "python run_server.py"

timeout /t 3 /nobreak > nul

echo Starting frontend development server...
start "Frontend Server" cmd /k "npm run dev"

echo.
echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
pause
"""
    
    # Production startup script
    prod_script = """@echo off
echo Starting Boutique Work Orders Management System (Production)
echo =============================================================

echo Building frontend...
call npm run build

echo Starting backend server...
start "Backend Server" cmd /k "python run_server.py"

echo.
echo System started in production mode
echo Backend: http://localhost:8000
echo Frontend: Served from backend static files
echo API Docs: http://localhost:8000/docs
echo.
pause
"""
    
    # Write development script
    with open("start_development.bat", "w") as f:
        f.write(dev_script)
    
    # Write production script
    with open("start_production.bat", "w") as f:
        f.write(prod_script)
    
    print("✅ Startup scripts created:")
    print("   - start_development.bat (for development)")
    print("   - start_production.bat (for production)")

def create_docker_files():
    """Create Docker configuration files"""
    print("\n🐳 Creating Docker configuration...")
    
    # Dockerfile
    dockerfile_content = """# Multi-stage build for Boutique Work Orders Management System
FROM node:18-alpine AS frontend-builder

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

FROM python:3.11-slim

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY app/ ./app/
COPY run_server.py .

# Copy built frontend
COPY --from=frontend-builder /app/dist ./static

# Expose port
EXPOSE 8000

# Start the application
CMD ["python", "run_server.py"]
"""
    
    # Docker Compose
    docker_compose_content = """version: '3.8'

services:
  boutique-app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENV=production
    volumes:
      - ./boutique_orders.db:/app/boutique_orders.db
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - boutique-app
    restart: unless-stopped
"""
    
    # Nginx configuration
    nginx_config = """events {
    worker_connections 1024;
}

http {
    upstream backend {
        server boutique-app:8000;
    }

    server {
        listen 80;
        server_name localhost;

        location / {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
"""
    
    # Write Docker files
    with open("Dockerfile", "w") as f:
        f.write(dockerfile_content)
    
    with open("docker-compose.yml", "w") as f:
        f.write(docker_compose_content)
    
    with open("nginx.conf", "w") as f:
        f.write(nginx_config)
    
    print("✅ Docker configuration created:")
    print("   - Dockerfile")
    print("   - docker-compose.yml")
    print("   - nginx.conf")

def create_deployment_guide():
    """Create deployment guide"""
    print("\n📚 Creating deployment guide...")
    
    guide_content = """# Boutique Work Orders Management System - Deployment Guide

## Quick Start

### Development Mode
1. Run `python deploy.py` to set up the environment
2. Run `start_development.bat` to start both servers
3. Access:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Production Mode
1. Run `python deploy.py` to set up the environment
2. Run `start_production.bat` to start in production mode
3. Access:
   - Application: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Manual Setup

### Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Start backend server
python run_server.py
```

### Frontend Setup
```bash
# Install Node.js dependencies
npm install

# Development mode
npm run dev

# Production build
npm run build
```

## Docker Deployment

### Using Docker Compose (Recommended)
```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Using Docker directly
```bash
# Build image
docker build -t boutique-orders .

# Run container
docker run -p 8000:8000 -v $(pwd)/boutique_orders.db:/app/boutique_orders.db boutique-orders
```

## Environment Variables

- `ENV`: Set to 'production' for production mode
- `DATABASE_URL`: Database connection string (optional, defaults to SQLite)
- `API_BASE_URL`: Backend API URL for frontend (defaults to http://localhost:8000)

## File Structure

```
boutique-sync-view-main/
├── app/                    # Backend Python code
├── src/                    # Frontend React code
├── public/                 # Static assets
├── requirements.txt        # Python dependencies
├── package.json           # Node.js dependencies
├── run_server.py          # Backend server startup
├── deploy.py              # Deployment script
├── start_development.bat  # Development startup
├── start_production.bat   # Production startup
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose configuration
└── nginx.conf             # Nginx configuration
```

## API Endpoints

### Work Orders
- `GET /work-orders/` - List all work orders
- `POST /work-orders/` - Create new work order
- `GET /work-orders/{id}` - Get specific work order
- `PUT /work-orders/{id}` - Update work order
- `DELETE /work-orders/{id}` - Delete work order

### Clients
- `GET /clients/` - List all clients
- `POST /clients/` - Create new client
- `GET /clients/summary/{id}` - Get client summary

### Dashboard
- `GET /dashboard/summary` - Get dashboard statistics

## Troubleshooting

### Common Issues

1. **Port already in use**
   - Change ports in run_server.py (backend) or vite.config.ts (frontend)

2. **Database connection issues**
   - Ensure SQLite database file has proper permissions
   - Check database path in app/database.py

3. **CORS issues**
   - Verify CORS settings in app/main.py
   - Ensure frontend API_BASE_URL matches backend URL

4. **Build failures**
   - Clear node_modules and reinstall: `rm -rf node_modules && npm install`
   - Clear Python cache: `find . -name "*.pyc" -delete`

### Support

For issues and support, check:
1. Backend logs in the terminal
2. Frontend console in browser developer tools
3. API documentation at http://localhost:8000/docs
"""
    
    with open("DEPLOYMENT_GUIDE.md", "w") as f:
        f.write(guide_content)
    
    print("✅ Deployment guide created: DEPLOYMENT_GUIDE.md")

def main():
    """Main deployment function"""
    print("🚀 Boutique Work Orders Management System - Deployment Setup")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists("package.json") or not os.path.exists("requirements.txt"):
        print("❌ Error: Please run this script from the project root directory")
        print("   (The directory should contain both package.json and requirements.txt)")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Missing dependencies. Please install Python and Node.js")
        sys.exit(1)
    
    # Setup backend
    if not setup_backend():
        print("❌ Backend setup failed")
        sys.exit(1)
    
    # Setup frontend
    if not setup_frontend():
        print("❌ Frontend setup failed")
        sys.exit(1)
    
    # Create startup scripts
    create_startup_scripts()
    
    # Create Docker files
    create_docker_files()
    
    # Create deployment guide
    create_deployment_guide()
    
    print("\n🎉 Deployment setup completed successfully!")
    print("\nNext steps:")
    print("1. For development: Run 'start_development.bat'")
    print("2. For production: Run 'start_production.bat'")
    print("3. For Docker: Run 'docker-compose up -d'")
    print("4. Read DEPLOYMENT_GUIDE.md for detailed instructions")
    print("\nAccess points:")
    print("- Frontend (dev): http://localhost:5173")
    print("- Backend API: http://localhost:8000")
    print("- API Docs: http://localhost:8000/docs")

if __name__ == "__main__":
    main()
