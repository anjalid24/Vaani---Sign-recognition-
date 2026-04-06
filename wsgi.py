"""
WSGI entry point for Render deployment.
This file allows Render to find and run the Flask app.
"""
import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

# Import the Flask app
from app import app

if __name__ == "__main__":
    app.run()
