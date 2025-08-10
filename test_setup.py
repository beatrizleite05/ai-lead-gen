#!/usr/bin/env python3
"""
Test script to verify that all required dependencies are installed and working.
"""

def test_imports():
    """Test that all major dependencies can be imported."""
    try:
        print("🔍 Testing imports...")
        
        # Core web framework
        import fastapi
        print("✅ FastAPI imported successfully")
        
        # Database
        import sqlalchemy
        print("✅ SQLAlchemy imported successfully")
        
        # AI Framework
        import crewai
        print("✅ CrewAI imported successfully")
        
        # Language models
        import langchain
        print("✅ LangChain imported successfully")
        
        import openai
        print("✅ OpenAI imported successfully")
        
        # Data processing
        import pandas
        print("✅ Pandas imported successfully")
        
        import requests
        print("✅ Requests imported successfully")
        
        # Utilities
        import pydantic
        print("✅ Pydantic imported successfully")
        
        print("\n🎉 All dependencies imported successfully!")
        print("Your virtual environment is ready to use!")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_imports()
