#!/bin/bash
# Autonomous SDLC Framework Wrapper
# Automatically activates venv and runs the framework

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if at least one argument provided
if [ $# -eq 0 ]; then
    echo "Autonomous SDLC Framework"
    echo ""
    echo "Usage: ./sdlc.sh <target_directory> [options]"
    echo ""
    echo "Options:"
    echo "  --no-git            Skip git operations"
    echo "  --issue N           Process only issue N"
    echo "  --max-turns N       Set max turns for Developer (default: 50)"
    echo "                      Use 100-200 for large projects"
    echo ""
    echo "Examples:"
    echo "  ./sdlc.sh ~/my-project"
    echo "  ./sdlc.sh ~/my-project --max-turns 200"
    echo "  ./sdlc.sh ~/my-project --no-git --max-turns 150"
    echo "  ./sdlc.sh ~/my-project --issue 1 --max-turns 100"
    exit 1
fi

# Activate virtual environment
source "$SCRIPT_DIR/.venv/bin/activate"

# Run the framework with all arguments
python "$SCRIPT_DIR/run_sdlc.py" "$@"
