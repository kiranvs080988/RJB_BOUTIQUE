#!/bin/bash

# Backend deployment script to Azure VM
# Usage: ./deploy.sh
# Default SSH key: ~/Downloads/rjb-server_key.pem

set -e  # Exit on any error

# Configuration
AZURE_HOST="20.244.2.80"
AZURE_USER="azureuser"
SSH_KEY="${1:-~/Downloads/rjb-server_key.pem}"
DEPLOY_DIR="/opt/rjb-boutique-backend"
SERVICE_NAME="rjb-boutique-backend"

echo "🚀 Starting backend deployment..."
echo "🔑 Using SSH key: $SSH_KEY"
echo "📍 Deploying to: $AZURE_USER@$AZURE_HOST:$DEPLOY_DIR"

# Step 1: Create deployment directory on server if it doesn't exist
echo "📁 Creating deployment directory..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo mkdir -p $DEPLOY_DIR && sudo chown -R $AZURE_USER:$AZURE_USER $DEPLOY_DIR"

# Step 2: Stop existing service if running
echo "🛑 Stopping existing service..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo systemctl stop $SERVICE_NAME 2>/dev/null || echo 'Service not running'"

# Step 3: Kill any existing uvicorn processes (systemd stop should handle this)
echo "🔪 Ensuring no uvicorn processes are running..."

# Step 4: Sync files to server (excluding unnecessary files)
echo "📤 Uploading backend files to server..."
rsync -avz --delete \
  --exclude='venv/' \
  --exclude='__pycache__/' \
  --exclude='*.pyc' \
  --exclude='*.pyo' \
  --exclude='*.pyd' \
  --exclude='.git/' \
  --exclude='.gitignore' \
  --exclude='.env' \
  --exclude='*.db' \
  --exclude='*.sqlite' \
  --exclude='*.sqlite3' \
  --exclude='boutique_orders.db' \
  --exclude='boutique_orders_v2.db' \
  --exclude='.DS_Store' \
  --exclude='Thumbs.db' \
  --exclude='.vscode/' \
  --exclude='.idea/' \
  --exclude='*.log' \
  --exclude='.coverage' \
  --exclude='htmlcov/' \
  --exclude='.pytest_cache/' \
  --exclude='*.egg-info/' \
  --exclude='deploy.sh' \
  -e "ssh -i $SSH_KEY" \
  ./ "$AZURE_USER@$AZURE_HOST:$DEPLOY_DIR/"

echo "✅ Files uploaded successfully"

# Step 5: Set up Python virtual environment and install dependencies
echo "🐍 Setting up Python virtual environment..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" << 'EOF'
cd /opt/rjb-boutique-backend
echo "  → Removing old virtual environment..."
rm -rf venv
echo "  → Creating new virtual environment..."
python3 -m venv venv
echo "  → Activating virtual environment..."
source venv/bin/activate
echo "  → Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✅ Virtual environment setup complete"
EOF

# Step 6: Copy systemd service file
echo "⚙️  Installing systemd service..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo cp $DEPLOY_DIR/rjb-boutique-backend.service /etc/systemd/system/$SERVICE_NAME.service"

# Step 7: Reload systemd daemon
echo "🔄 Reloading systemd daemon..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo systemctl daemon-reload"

# Step 8: Enable service to start on boot
echo "🔧 Enabling service..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo systemctl enable $SERVICE_NAME"

# Step 9: Start the service
echo "▶️  Starting service..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo systemctl start $SERVICE_NAME"

# Step 10: Wait a moment for service to start
sleep 2

# Step 11: Check service status
echo "📊 Checking service status..."
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo systemctl status $SERVICE_NAME --no-pager" || true

# Step 12: Show recent logs
echo ""
echo "📋 Recent service logs:"
ssh -i "$SSH_KEY" "$AZURE_USER@$AZURE_HOST" "sudo journalctl -u $SERVICE_NAME -n 20 --no-pager" || true

echo ""
echo "✅ Deployment completed successfully!"
echo "🌐 Backend API should be running at: http://$AZURE_HOST:8000"
echo "📚 API Documentation: http://$AZURE_HOST:8000/docs"
echo ""
echo "💡 Useful commands:"
echo "   Check status:  ssh -i $SSH_KEY $AZURE_USER@$AZURE_HOST 'sudo systemctl status $SERVICE_NAME'"
echo "   View logs:     ssh -i $SSH_KEY $AZURE_USER@$AZURE_HOST 'sudo journalctl -u $SERVICE_NAME -f'"
echo "   Restart:       ssh -i $SSH_KEY $AZURE_USER@$AZURE_HOST 'sudo systemctl restart $SERVICE_NAME'"
echo "   Stop:          ssh -i $SSH_KEY $AZURE_USER@$AZURE_HOST 'sudo systemctl stop $SERVICE_NAME'"
