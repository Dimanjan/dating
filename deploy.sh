#!/bin/bash

# Marriage Platform Deployment Script

echo "🚀 Starting Marriage Platform Deployment..."

# Backend deployment
echo "📦 Setting up backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Run migrations
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "✅ Backend setup complete!"

# Frontend deployment
echo "📦 Setting up frontend..."
cd ../frontend

# Install dependencies
echo "Installing Node.js dependencies..."
npm install

# Build the application
echo "Building Next.js application..."
npm run build

echo "✅ Frontend setup complete!"

echo "🎉 Deployment setup complete!"
echo ""
echo "To start the development servers:"
echo "Backend: cd backend && source venv/bin/activate && python manage.py runserver"
echo "Frontend: cd frontend && npm run dev"
echo ""
echo "Backend will be available at: http://localhost:8000"
echo "Frontend will be available at: http://localhost:3000"
