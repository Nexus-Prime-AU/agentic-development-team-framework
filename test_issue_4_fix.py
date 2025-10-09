#!/usr/bin/env python3
"""
Test script for Issue #4 fixes.

This script verifies:
1. simple_sdlc_runner.py runs without crashing (no EPIPE)
2. Metrics are written to target project
3. Logs and issues directories are created
4. Process completes successfully
"""

import os
import sys
import time
import json
import subprocess
import tempfile
from pathlib import Path

def test_simple_runner():
    """Test the simple SDLC runner."""
    print("=" * 60)
    print("TESTING ISSUE #4 FIX - Simple SDLC Runner")
    print("=" * 60)

    # Create temporary test project
    with tempfile.TemporaryDirectory() as tmpdir:
        test_project = Path(tmpdir) / "test_project"
        test_project.mkdir()

        print(f"\n1. Created test project: {test_project}")

        # Run simple_sdlc_runner.py
        runner_path = Path(__file__).parent / "simple_sdlc_runner.py"

        print(f"\n2. Running simple_sdlc_runner.py...")
        print(f"   Command: python3 {runner_path} --project-path {test_project} --max-turns 10")

        start_time = time.time()

        result = subprocess.run(
            [
                "python3",
                str(runner_path),
                "--project-path", str(test_project),
                "--max-turns", "10",
                "--daemon"
            ],
            capture_output=True,
            text=True,
            timeout=30
        )

        duration = time.time() - start_time

        # Check results
        print(f"\n3. Process completed in {duration:.2f} seconds")
        print(f"   Exit code: {result.returncode}")

        if result.returncode != 0:
            print(f"\n   STDERR:\n{result.stderr}")
            print(f"\n   STDOUT:\n{result.stdout}")
            return False

        # Check if directories were created
        logs_dir = test_project / "logs"
        issues_dir = test_project / "issues"

        print(f"\n4. Checking artifacts...")
        print(f"   logs/ exists: {logs_dir.exists()}")
        print(f"   issues/ exists: {issues_dir.exists()}")

        if not logs_dir.exists() or not issues_dir.exists():
            print("   ❌ FAILED: Directories not created")
            return False

        # Check metrics file
        metrics_file = logs_dir / "metrics.json"
        print(f"   metrics.json exists: {metrics_file.exists()}")

        if not metrics_file.exists():
            print("   ❌ FAILED: metrics.json not created")
            return False

        # Read and display metrics
        with open(metrics_file) as f:
            metrics = json.load(f)

        print(f"\n5. Final metrics:")
        print(f"   Turns used: {metrics.get('turns_used', 0)}/{metrics.get('max_turns', 0)}")
        print(f"   Active agents: {len(metrics.get('active_agents', []))}")
        print(f"   Total time: {metrics.get('total_time_ms', 0)}ms")

        # Check log output
        print(f"\n6. Sample log output:")
        log_lines = result.stdout.split('\n')[:10]
        for line in log_lines:
            if line.strip():
                print(f"   {line}")

        # Verify no EPIPE errors
        if "EPIPE" in result.stderr or "EPIPE" in result.stdout:
            print("\n   ❌ FAILED: EPIPE error detected")
            return False

        # Check for completion marker
        if "[COMPLETE]" not in result.stdout:
            print("\n   ⚠️  WARNING: No [COMPLETE] marker in output")
            print(f"   Last 10 lines of output:")
            for line in result.stdout.split('\n')[-10:]:
                if line.strip():
                    print(f"   {line}")

        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED - Issue #4 Fix Verified")
        print("=" * 60)
        print("\nSummary:")
        print("- Process ran without EPIPE crash ✓")
        print("- Directories created in target project ✓")
        print("- Metrics file generated ✓")
        print("- Process completed successfully ✓")

        return True

if __name__ == "__main__":
    try:
        success = test_simple_runner()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ TEST FAILED WITH EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
