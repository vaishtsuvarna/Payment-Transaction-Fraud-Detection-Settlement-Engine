import sys
import os

# Adds the project root to Python path so 'from src.x import y' works
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))