#!/usr/bin/env python
"""
Launch the Cover Letter Generator application.
Run this file to start the desktop app.
"""

import sys
import os

# Add the project root to the path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.main import main

if __name__ == "__main__":
    main()
