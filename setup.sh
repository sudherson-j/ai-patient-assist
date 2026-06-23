#!/bin/bash

# Patient Assist AI - Setup Script
# One-command setup for both backend and frontend

set -e  # Exit on error

echo "🚀 Patient Assist AI - Complete Setup"
echo "======================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "\n${BLUE}1. Checking prerequisites...${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10+"
    exit 1
fi
echo -e "✅ Python: $(python3 --version)"

# Check Node
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+"
    exit 1
fi
echo -e "✅ Node.js: $(node --version)"

# Check npm
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed. Please install npm"
    exit 1
fi
echo -e "✅ npm: $(npm --version)"

# Check ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${YELLOW}⚠️  ffmpeg is not installed. Installing...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install ffmpeg
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update && sudo apt-get install -y ffmpeg
    else
        echo "❌ Please install ffmpeg manually"
        exit 1
    fi
fi
echo -e "✅ ffmpeg: $(ffmpeg -version | head -n 1)"

# Setup Python Virtual Environment
echo -e "\n${BLUE}2. Setting up Python virtual environment...${NC}"
if [ ! -d "pdf_venv" ]; then
    python3 -m venv pdf_venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
source pdf_venv/bin/activate || . pdf_venv/Scripts/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt
echo -e "${GREEN}✅ Python dependencies installed${NC}"

# Setup .env file
echo -e "\n${BLUE}3. Setting up environment variables...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created .env file (please edit with your API key)"
    echo "🔑 Edit .env and add your GROQ_API_KEY"
else
    echo "✅ .env file already exists"
fi

# Initialize database
echo -e "\n${BLUE}4. Initializing database...${NC}"
python << 'EOF'
from patient_assist.db import init_db
init_db()
print("✅ Database initialized successfully")
EOF

# Setup Frontend
echo -e "\n${BLUE}5. Setting up frontend...${NC}"
cd client

if [ ! -d "node_modules" ]; then
    npm install
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
else
    echo "✅ Frontend dependencies already exist"
fi

cd ..

# Final instructions
echo -e "\n${GREEN}✅ Setup Complete!${NC}"
echo ""
echo -e "${BLUE}Next Steps:${NC}"
echo ""
echo "1️⃣  Edit .env and add your GROQ_API_KEY"
echo "   nano .env  # or use your editor"
echo ""
echo "2️⃣  In Terminal 1 - Start Backend:"
echo "   source pdf_venv/bin/activate"
echo "   python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000"
echo ""
echo "3️⃣  In Terminal 2 - Start Frontend:"
echo "   cd client"
echo "   npm start"
echo ""
echo "4️⃣  Open browser:"
echo "   http://localhost:3000"
echo ""
echo "5️⃣  Test login (any phone + password):"
echo "   Phone: 1234567890"
echo "   Password: password"
echo ""
echo "📚 Documentation:"
echo "   - MONOREPO_README.md - Main guide"
echo "   - COMPREHENSIVE_LEARNING_GUIDE.md - Learning resource"
echo "   - TESTING_GUIDE.md - Test scenarios"
echo ""
