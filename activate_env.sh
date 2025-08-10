#!/bin/bash
# Activation script for AI Lead Gen project

# Navigate to project directory
cd /home/bia/Documents/ai-lead-gen

# Activate virtual environment
source .venv/bin/activate

echo "✅ Virtual environment activated!"
echo "Python path: $(which python)"
echo "Python version: $(python --version)"
echo ""
echo "To run the FastAPI server:"
echo "cd backend && python main.py"
echo ""
echo "To deactivate the environment, run: deactivate"
