#!/bin/bash

# Frontend deployment script to Azure VM
# Usage: ./deploy.sh
# Default SSH key: ~/Downloads/rjb-server_key.pem

set -e  # Exit on any error

# Configuration
AZURE_HOST="20.244.2.80"
AZURE_USER="azureuser"
SSH_KEY="${1:-~/Downloads/rjb-server_key.pem}"
NGINX_DIR="/usr/share/nginx/html"
TEMP_DIR="~/boutique-frontend"

echo "🚀 Starting website deployment..."
echo "🔑 Using SSH key: $SSH_KEY"

# Step 1: Build the project
echo "🔨 Building project..."
npm run build
if [ $? -ne 0 ]; then
    echo "❌ Build failed"
    exit 1
fi
echo "✅ Build completed"

# Step 2: Clear the nginx html directory
echo "🗑️  Clearing nginx directory..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo rm -rf $NGINX_DIR/*"

# Step 3: Deploy files to temp directory first
echo "📤 Uploading files to server..."
rsync -avz --no-perms --no-owner --no-group --no-times \
  -e "ssh -i $SSH_KEY" \
  dist/* "$AZURE_USER@$AZURE_HOST:$TEMP_DIR/"

# Step 4: Move files from temp to nginx directory with sudo
echo "🔄 Moving files to nginx directory..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo cp -r $TEMP_DIR/* $NGINX_DIR/"

# Step 5: Set proper permissions
echo "🔐 Setting file permissions..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo chown -R www-data:www-data $NGINX_DIR && sudo chmod -R 755 $NGINX_DIR"

# Step 6: Clean up temp directory
echo "🧹 Cleaning up temp files..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "rm -rf $TEMP_DIR"

# Step 7: Restart nginx (optional)
echo "🔄 Restarting nginx..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo systemctl restart nginx"

echo "✅ Deployment completed successfully!"
echo "🌐 Your website should be live at: http://$AZURE_HOST"
