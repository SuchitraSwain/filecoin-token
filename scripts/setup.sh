#!/bin/bash

# PLDG Project Setup Script

echo "🚀 Setting up PLDG project..."

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+"
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9+"
    exit 1
fi

# Setup contracts
echo "📦 Setting up contracts..."
cd contracts
if [ ! -d "node_modules" ]; then
    npm install
fi
cd ..

# Setup backend
echo "🐍 Setting up backend..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt
cd ..

# Setup frontend
echo "⚛️  Setting up frontend..."
cd frontend
if [ ! -d "node_modules" ]; then
    npm install
fi
cd ..

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Deploy contract: cd contracts && npm run deploy"
echo "2. Update .env files with contract address"
echo "3. Start backend: cd backend && python main.py"
echo "4. Start frontend: cd frontend && npm start"

