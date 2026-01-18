#!/bin/bash

# Setup script for Task Management System
# Run this from the project root directory

echo ""
echo "============================================"
echo "Task Management System - Setup Script"
echo "============================================"
echo ""

# Backend Setup
echo "[1/4] Setting up backend..."
cd backend
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate
echo "Installing dependencies..."
pip install -r requirements.txt
echo "Running migrations..."
python manage.py migrate
echo ""
echo "✓ Backend setup complete!"
echo "  Run: python manage.py runserver"
echo ""

# Return to root
cd ..

# Frontend Setup
echo "[2/4] Setting up frontend..."
cd frontend
echo "Installing dependencies..."
npm install
cd ..
echo ""
echo "✓ Frontend setup complete!"
echo "  Run: npm start"
echo ""

# Summary
echo "[3/4] Next steps:"
echo ""
echo "1. Open 2 terminals in the project root"
echo ""
echo "   Terminal 1 - Backend:"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "   Terminal 2 - Frontend:"
echo "   cd frontend"
echo "   npm start"
echo ""
echo "2. Navigate to http://localhost:3000"
echo "   Login with any username/password"
echo ""
echo "3. Create tasks and test AI commands"
echo ""
echo "============================================"
echo "Setup complete! See QUICK_START.md for more."
echo "============================================"
echo ""
