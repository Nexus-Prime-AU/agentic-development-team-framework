#!/usr/bin/env python3
"""
Simple runner for build verification
"""

import subprocess
import sys
from pathlib import Path

def main():
    """Run build verification script"""
    project_root = Path(__file__).parent
    build_script = project_root / "build_verification.py"

    # Run the build verification script
    result = subprocess.run(
        [sys.executable, str(build_script)],
        cwd=str(project_root)
    )

    sys.exit(result.returncode)

if __name__ == "__main__":
    main()
