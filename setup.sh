#!/bin/bash

# ============================================================================
# ECG Heart Disease Classifier - Installation Script for Linux/Mac
# ============================================================================
# This script automates the setup process for the ECG classifier project
# ============================================================================

echo ""
echo "============================================================================"
echo "  ECG Heart Disease Classifier - Setup Script"
echo "============================================================================"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
echo -e "${GREEN}[STEP 1]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} Python 3 is not installed"
    echo "Please install Python 3.8+ using:"
    echo "  macOS: brew install python3"
    echo "  Linux: sudo apt-get install python3 python3-pip"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}[OK]${NC} Python is installed: $PYTHON_VERSION"

# Check if pip is available
echo ""
echo -e "${GREEN}[STEP 2]${NC} Checking pip installation..."
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} pip3 is not available"
    exit 1
fi

PIP_VERSION=$(pip3 --version)
echo -e "${GREEN}[OK]${NC} pip is available: $PIP_VERSION"

# Check MySQL
echo ""
echo -e "${GREEN}[STEP 3]${NC} Checking MySQL installation..."
if ! command -v mysql &> /dev/null; then
    echo -e "${YELLOW}[WARNING]${NC} MySQL might not be installed"
    echo "Install MySQL using:"
    echo "  macOS: brew install mysql"
    echo "  Linux: sudo apt-get install mysql-server"
else
    MYSQL_VERSION=$(mysql --version)
    echo -e "${GREEN}[OK]${NC} MySQL is installed: $MYSQL_VERSION"
fi

# Create virtual environment
echo ""
echo -e "${GREEN}[STEP 4]${NC} Creating virtual environment..."
if [ -d "env" ]; then
    echo "Virtual environment already exists. Skipping creation."
else
    python3 -m venv env
    if [ $? -ne 0 ]; then
        echo -e "${RED}[ERROR]${NC} Failed to create virtual environment"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Virtual environment created"
fi

# Activate virtual environment
echo ""
echo -e "${GREEN}[STEP 5]${NC} Activating virtual environment..."
source env/bin/activate
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR]${NC} Failed to activate virtual environment"
    exit 1
fi
echo -e "${GREEN}[OK]${NC} Virtual environment activated"

# Upgrade pip
echo ""
echo -e "${GREEN}[STEP 6]${NC} Upgrading pip..."
python -m pip install --upgrade pip --quiet
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}[WARNING]${NC} Failed to upgrade pip, continuing anyway..."
fi
echo -e "${GREEN}[OK]${NC} pip upgraded"

# Install requirements
echo ""
echo -e "${GREEN}[STEP 7]${NC} Installing Python packages..."
echo "This may take a few minutes..."
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR]${NC} Failed to install requirements"
    echo "Try running manually: pip install -r requirements.txt"
    exit 1
fi
echo -e "${GREEN}[OK]${NC} All packages installed"

# Create .env file
echo ""
echo -e "${GREEN}[STEP 8]${NC} Setting up configuration..."
if [ -f ".env" ]; then
    echo ".env file already exists"
else
    echo "Creating .env from template..."
    cp .env.example .env
    echo -e "${GREEN}[OK]${NC} .env file created (update with your MySQL credentials)"
fi

# Final summary
echo ""
echo "============================================================================"
echo "  Setup Complete!"
echo "============================================================================"
echo ""
echo -e "${GREEN}Next steps:${NC}"
echo ""
echo "1. ${YELLOW}Configure Database:${NC}"
echo "   - Update credentials in .env file if needed"
echo "   - Run: mysql -u root -p < database.sql"
echo ""
echo "2. ${YELLOW}Download Dataset:${NC}"
echo "   - Get from: https://www.kaggle.com/datasets/shayanfazeli/heartbeat"
echo "   - Extract mitbih_train.csv to project root"
echo ""
echo "3. ${YELLOW}Train Model:${NC}"
echo "   - Activate environment: source env/bin/activate"
echo "   - Run: python model/train_model.py"
echo ""
echo "4. ${YELLOW}Start Server:${NC}"
echo "   - Run: python app.py"
echo "   - Open: http://localhost:5000"
echo ""
echo "============================================================================"
echo ""
echo -e "${GREEN}Virtual environment is already activated.${NC}"
echo "To activate it in future sessions, run:"
echo "  source env/bin/activate"
echo ""
