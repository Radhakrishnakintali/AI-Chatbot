#!/bin/bash
echo "Building LUMINA React Frontend..."
cd frontend
echo "Installing dependencies..."
npm install
echo "Building React app..."
npm run build
echo "Build complete!"
cd ..
echo "React build is ready. The backend will automatically serve it."