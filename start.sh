#!/bin/bash

echo "========================================"
echo "🧬 LUMINA Pharmaceutical Deviation Management System"
echo "========================================"
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to create virtual environment${NC}"
        echo "Please ensure Python 3.8+ is installed"
        exit 1
    fi
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${GREEN}✅ Virtual environment found${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies need to be installed/updated
echo "Checking dependencies..."
python -c "import fastapi, uvicorn, snowflake.connector, pydantic" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Installing/updating dependencies..."
    
    # Upgrade pip first to avoid compatibility issues
    python -m pip install --upgrade pip
    
    # Install with better error handling
    pip install -r requirements.txt --upgrade --no-cache-dir
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to install dependencies${NC}"
        echo -e "${YELLOW}💡 Common solutions:${NC}"
        echo "   1. Check Python version: python --version (need 3.8+)"
        echo "   2. Try: pip install pydantic==2.5.0"
        echo "   3. See PYDANTIC_TROUBLESHOOTING.md for detailed help"
        exit 1
    fi
    echo -e "${GREEN}✅ Dependencies installed/updated${NC}"
else
    echo -e "${GREEN}✅ Dependencies are up to date${NC}"
fi

# Check configuration
if [ ! -f ".env" ]; then
    echo "Creating configuration from template..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please configure your Snowflake credentials in .env file${NC}"
    echo -e "${YELLOW}⚠️  Add your OpenAI API key for best performance${NC}"
fi

# Start the application
echo
echo "========================================"
echo -e "${BLUE}🚀 Starting LUMINA System...${NC}"
echo "========================================"
echo
echo -e "${GREEN}📊 Dashboard:${NC}    http://localhost:8001/dashboard"
echo -e "${GREEN}🤖 AI Assistant:${NC} Available in dashboard (bottom-right)"
echo -e "${GREEN}📖 API Docs:${NC}     http://localhost:8001/docs"
echo -e "${GREEN}❤️  Health:${NC}       http://localhost:8001/health"
echo
echo -e "${YELLOW}Press Ctrl+C to stop the application${NC}"
echo "========================================"
echo

# Start the server in background
echo "Starting server..."
python run.py &
SERVER_PID=$!

# Wait for server to start
echo "Waiting for server to start..."
sleep 8

# Check if server is running and open dashboard
python -c "import requests; requests.get('http://localhost:8001/health', timeout=2)" > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Server started successfully${NC}"
    echo "Opening dashboard in browser..."
    if command -v xdg-open > /dev/null; then
        # Linux
        xdg-open "http://localhost:8001/dashboard"
    elif command -v open > /dev/null; then
        # macOS
        open "http://localhost:8001/dashboard"
    else
        echo "Please manually open: http://localhost:8001/dashboard"
    fi
else
    echo -e "${YELLOW}⚠️  Server may still be starting. Please check http://localhost:8001/dashboard manually${NC}"
fi

echo
echo "Server is running. Check the dashboard in your browser."
echo -e "${YELLOW}Press Ctrl+C to stop...${NC}"

# Wait for the server process
wait $SERVER_PID