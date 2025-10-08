#!/usr/bin/env python3
"""
Direct execution wrapper for build verification
This script can be run directly to perform build verification
"""

import subprocess
import sys
from pathlib import Path

def main():
    """Execute build verification"""
    project_root = Path(__file__).parent
    verification_script = project_root / "manual_build_verification.py"

    print("=" * 70)
    print("EXECUTING BUILD VERIFICATION")
    print("=" * 70)
    print(f"\nProject: {project_root}")
    print(f"Script: {verification_script}\n")

    # Run the verification script directly
    result = subprocess.run(
        [sys.executable, str(verification_script)],
        cwd=str(project_root),
        env={'PYTHONPATH': str(project_root)}
    )

    return result.returncode

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
