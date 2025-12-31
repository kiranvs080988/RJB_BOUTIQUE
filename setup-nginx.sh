#!/bin/bash

# Nginx installation and configuration script for Azure VM
# Usage: ./setup-nginx.sh
# This script should be run ONCE to set up nginx on the Azure VM

set -e  # Exit on any error

# Configuration
AZURE_HOST="20.244.2.80"
AZURE_USER="azureuser"
SSH_KEY="${1:-~/Downloads/rjb-server_key.pem}"

echo "🚀 Setting up nginx on Azure VM..."
echo "🔑 Using SSH key: $SSH_KEY"
echo "📍 Connecting to: $AZURE_USER@$AZURE_HOST"

# Install nginx and create necessary directories
echo "📦 Installing nginx and setting up directories..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" << 'EOF'
# Update package list
sudo yum update -y

# Install nginx
sudo yum install -y nginx

# Create necessary directories
sudo mkdir -p /opt/db
sudo mkdir -p /opt/uploads
sudo mkdir -p /opt/conf

# Set ownership for application directories
sudo chown -R azureuser:azureuser /opt/db
sudo chown -R azureuser:azureuser /opt/uploads
sudo chown -R azureuser:azureuser /opt/conf
sudo chmod -R 755 /opt/db
sudo chmod -R 755 /opt/uploads
sudo chmod -R 755 /opt/conf

# Create .env file for backend
sudo tee /opt/conf/.env > /dev/null << 'ENVEOF'
SECRET_KEY=your-secret-key-change-in-production-make-it-very-long-and-random
JWT_EXPIRY_SECS=86400
DATABASE_URL=sqlite:////opt/db/boutique_orders.db
ENVEOF

sudo chown azureuser:azureuser /opt/conf/.env
sudo chmod 600 /opt/conf/.env

# Create nginx configuration for RJB Boutique
sudo tee /etc/nginx/conf.d/rjb-boutique.conf > /dev/null << 'NGINXEOF'
# Backend API proxy
server {
    listen 8000;
    server_name _;

    location / {
        proxy_pass http://localhost:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Frontend
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;

    root /usr/share/nginx/html;
    index index.html;

    # Serve static files
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Proxy API requests to backend
    location /api/ {
        rewrite ^/api/(.*) /$1 break;
        proxy_pass http://localhost:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Serve uploaded images
    location /uploads/ {
        alias /opt/uploads/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
NGINXEOF

# Test nginx configuration
sudo nginx -t

# Enable and start nginx
sudo systemctl enable nginx
sudo systemctl restart nginx

# Configure firewall if firewalld is running
if sudo systemctl is-active --quiet firewalld; then
    echo "🔥 Configuring firewall..."
    sudo firewall-cmd --permanent --add-service=http
    sudo firewall-cmd --permanent --add-port=8000/tcp
    sudo firewall-cmd --reload
fi

echo "✅ Nginx setup complete!"
EOF

echo ""
echo "✅ Nginx installation and configuration completed!"
echo "🌐 Frontend will be accessible at: http://$AZURE_HOST"
echo "🔌 Backend API will be accessible at: http://$AZURE_HOST:8000"
echo ""
echo "📋 Next steps:"
echo "   1. Deploy backend: cd backend && ./deploy.sh"
echo "   2. Deploy frontend: cd frontend && ./deploy.sh"
