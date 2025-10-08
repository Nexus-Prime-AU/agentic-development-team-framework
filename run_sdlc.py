#!/usr/bin/env python3
"""
Autonomous SDLC Framework - Entry Point

Usage:
    python run_sdlc.py <target_directory> [options]

The target directory should contain:
    /requirements/1.txt (or any number)

The framework will:
    1. Find all requirements files in target/requirements/
    2. Process each one through the full SDLC
    3. Write code directly to the target directory
    4. Create /issues/ folder in target directory for PRDs and tasks

Options:
    --no-git            Skip git operations (just write code)
    --issue N           Process only issue number N
    --max-turns N       Set maximum turns for Developer agent (default: 50)
                        Use higher values (100-200) for large projects

Examples:
    # Process requirements in /Users/shane/my-project
    python run_sdlc.py /Users/shane/my-project

    # Large project with 200 turns
    python run_sdlc.py /Users/shane/my-project --max-turns 200

    # Process without git
    python run_sdlc.py /Users/shane/my-project --no-git

    # Process specific issue with custom turns
    python run_sdlc.py /Users/shane/my-project --issue 1 --max-turns 150
"""

import anyio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.orchestrator import SDLCOrchestrator


async def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    target_dir = Path(sys.argv[1]).resolve()

    # Parse options
    use_git = '--no-git' not in sys.argv
    specific_issue = None
    max_turns = 50  # Default

    if '--issue' in sys.argv:
        issue_idx = sys.argv.index('--issue')
        if issue_idx + 1 < len(sys.argv):
            specific_issue = sys.argv[issue_idx + 1]

    if '--max-turns' in sys.argv:
        turns_idx = sys.argv.index('--max-turns')
        if turns_idx + 1 < len(sys.argv):
            max_turns = int(sys.argv[turns_idx + 1])

    print(f"Target directory: {target_dir}")
    print(f"Git operations: {'Enabled' if use_git else 'Disabled'}")
    print(f"Max turns (Developer): {max_turns}")

    # Verify target directory exists
    if not target_dir.exists():
        print(f"\n❌ Error: Target directory not found: {target_dir}")
        print(f"Please create the directory first.")
        sys.exit(1)

    # Check for requirements folder
    requirements_dir = target_dir / "requirements"
    if not requirements_dir.exists():
        print(f"\n❌ Error: No requirements folder found in {target_dir}")
        print(f"Please create {requirements_dir} and add requirements files (e.g., 1.txt)")
        sys.exit(1)

    # Find requirements files
    req_files = sorted(requirements_dir.glob("*.txt"))

    if not req_files:
        print(f"\n❌ Error: No requirements files found in {requirements_dir}")
        print(f"Please add requirements files (e.g., 1.txt, 2.txt)")
        sys.exit(1)

    print(f"\nFound {len(req_files)} requirements file(s):")
    for req_file in req_files:
        print(f"  - {req_file.name}")

    # Determine which issues to process
    if specific_issue:
        issues_to_process = [specific_issue]
        print(f"\nProcessing only issue: {specific_issue}")
    else:
        # Extract issue numbers from filenames (e.g., "1.txt" -> "1")
        issues_to_process = [f.stem for f in req_files]
        print(f"\nProcessing all issues: {', '.join(issues_to_process)}")

    # Create orchestrator
    orchestrator = SDLCOrchestrator(
        target_dir=str(target_dir),
        use_git=use_git,
        max_turns=max_turns
    )

    # Process each issue
    for issue_number in issues_to_process:
        print(f"\n{'='*80}")
        print(f"Processing Issue #{issue_number}")
        print(f"{'='*80}\n")

        try:
            await orchestrator.run_sdlc(issue_number)
        except Exception as e:
            print(f"\n❌ Failed to process issue #{issue_number}: {str(e)}")
            if len(issues_to_process) > 1:
                print(f"Continuing with remaining issues...")
            else:
                sys.exit(1)

    print(f"\n{'='*80}")
    print(f"All issues processed!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    anyio.run(main)
