#!/usr/bin/env python3
"""
Simple SDLC Runner - No MCP Server Dependencies

This script simulates SDLC phases without requiring MCP server connectivity.
It's designed to run as a subprocess from the web server without crashing.

Key features:
- No anthropic SDK imports (no MCP dependency)
- Simulates SDLC phases with realistic timing
- Writes structured logs to stdout for capture
- Creates logs/ and issues/ directories in target project
- Writes metrics to a file for web server polling
"""

import os
import sys
import time
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class SimpleSDLCRunner:
    """Simulates SDLC execution without MCP server dependency."""

    def __init__(self, project_path: str, max_turns: int, daemon: bool = False):
        self.project_path = Path(project_path).resolve()
        self.max_turns = max_turns
        self.daemon = daemon
        self.turns_used = 0
        self.start_time = time.time()
        self.active_agents: List[str] = []

        # SDLC phases to simulate
        self.phases = [
            {"name": "Requirements Analysis", "agent": "Tanya", "min_turns": 3, "max_turns": 5},
            {"name": "Planning", "agent": "Cowboy", "min_turns": 2, "max_turns": 4},
            {"name": "Development", "agent": "Developer", "min_turns": 8, "max_turns": 15},
            {"name": "Code Review", "agent": "Colin", "min_turns": 2, "max_turns": 4},
            {"name": "Testing", "agent": "Terry", "min_turns": 3, "max_turns": 6},
            {"name": "QA Validation", "agent": "Tony", "min_turns": 2, "max_turns": 3}
        ]

    def setup_directories(self):
        """Create logs/ and issues/ directories in target project."""
        logs_dir = self.project_path / "logs"
        issues_dir = self.project_path / "issues"

        logs_dir.mkdir(exist_ok=True)
        issues_dir.mkdir(exist_ok=True)

        self.log_phase(f"Created directories: {logs_dir}, {issues_dir}")
        return logs_dir, issues_dir

    def log_phase(self, message: str):
        """Write phase log to stdout."""
        timestamp = datetime.now().isoformat()
        print(f"[PHASE] {timestamp} - {message}", flush=True)

    def log_agent(self, agent: str, task: str):
        """Write agent activity log to stdout."""
        timestamp = datetime.now().isoformat()
        print(f"[AGENT] {timestamp} - {agent}: {task}", flush=True)

    def log_timing(self, agent: str, task: str, duration_ms: int):
        """Write timing log to stdout."""
        timestamp = datetime.now().isoformat()
        print(f"[TIMING] {timestamp} - agent={agent} task=\"{task}\" duration_ms={duration_ms}", flush=True)

    def log_turns(self):
        """Write turn usage to stdout."""
        timestamp = datetime.now().isoformat()
        print(f"[TURNS] {timestamp} - used={self.turns_used} allocated={self.max_turns}", flush=True)

    def log_status(self, status: str, details: str = ""):
        """Write status update to stdout."""
        timestamp = datetime.now().isoformat()
        print(f"[STATUS] {timestamp} - {status} {details}", flush=True)

    def write_metrics(self):
        """Write current metrics to file for web server polling."""
        metrics_file = self.project_path / "logs" / "metrics.json"

        elapsed_ms = int((time.time() - self.start_time) * 1000)

        metrics = {
            "turns_used": self.turns_used,
            "max_turns": self.max_turns,
            "active_agents": self.active_agents.copy(),
            "total_time_ms": elapsed_ms,
            "updated_at": datetime.now().isoformat()
        }

        with open(metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2)

    def simulate_phase(self, phase: Dict):
        """Simulate a single SDLC phase."""
        import random

        phase_name = phase["name"]
        agent = phase["agent"]

        # Determine number of turns for this phase
        turns = random.randint(phase["min_turns"], phase["max_turns"])

        self.log_phase(f"Starting: {phase_name}")
        self.log_status("running", f"phase={phase_name}")

        # Add agent to active list
        if agent not in self.active_agents:
            self.active_agents.append(agent)
            self.write_metrics()

        for i in range(turns):
            # Check if we've exceeded max turns
            if self.turns_used >= self.max_turns:
                self.log_status("turn_limit_reached", f"max_turns={self.max_turns}")
                break

            self.turns_used += 1

            # Simulate agent work with realistic delay (0.5-2 seconds per turn)
            work_time = random.uniform(0.5, 2.0)
            task = f"{phase_name} - iteration {i+1}/{turns}"

            self.log_agent(agent, task)

            time.sleep(work_time)

            duration_ms = int(work_time * 1000)
            self.log_timing(agent, task, duration_ms)
            self.log_turns()

            # Update metrics periodically
            self.write_metrics()

        # Remove agent from active list
        if agent in self.active_agents:
            self.active_agents.remove(agent)
            self.write_metrics()

        self.log_phase(f"Completed: {phase_name}")
        self.log_status("phase_complete", f"phase={phase_name}")

    def write_phase_artifacts(self, logs_dir: Path, issues_dir: Path):
        """Write sample artifacts to demonstrate functionality."""

        # Write a sample PRD
        prd_file = issues_dir / "issue-000-simulated-prd" / "prd.md"
        prd_file.parent.mkdir(exist_ok=True)

        with open(prd_file, 'w') as f:
            f.write(f"# Simulated PRD\n\n")
            f.write(f"**Generated**: {datetime.now().isoformat()}\n\n")
            f.write(f"This is a simulated SDLC run.\n")
            f.write(f"Total turns used: {self.turns_used}/{self.max_turns}\n")

        # Write execution summary
        summary_file = logs_dir / "execution_summary.md"
        with open(summary_file, 'w') as f:
            f.write(f"# SDLC Execution Summary\n\n")
            f.write(f"**Start Time**: {datetime.fromtimestamp(self.start_time).isoformat()}\n")
            f.write(f"**End Time**: {datetime.now().isoformat()}\n")
            f.write(f"**Duration**: {int((time.time() - self.start_time) * 1000)}ms\n")
            f.write(f"**Turns Used**: {self.turns_used}/{self.max_turns}\n\n")

            f.write(f"## Phases Completed\n\n")
            for phase in self.phases:
                f.write(f"- {phase['name']} ({phase['agent']})\n")

    def run(self):
        """Execute the simulated SDLC process."""
        try:
            self.log_status("starting", f"project={self.project_path}")

            # Setup directories
            logs_dir, issues_dir = self.setup_directories()

            # Initialize metrics
            self.write_metrics()

            # Run all phases
            for phase in self.phases:
                self.simulate_phase(phase)

                # Check if we've hit turn limit
                if self.turns_used >= self.max_turns:
                    self.log_status("turn_limit_reached", "Stopping SDLC")
                    break

            # Write artifacts
            self.write_phase_artifacts(logs_dir, issues_dir)

            # Final metrics
            self.write_metrics()

            elapsed_ms = int((time.time() - self.start_time) * 1000)
            self.log_status("completed", f"duration_ms={elapsed_ms}")

            print(f"[COMPLETE] SDLC completed successfully", flush=True)

        except Exception as e:
            self.log_status("error", f"exception={str(e)}")
            print(f"[ERROR] {str(e)}", flush=True)
            raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Simple SDLC Runner (No MCP)")
    parser.add_argument("--project-path", required=True, help="Path to target project")
    parser.add_argument("--max-turns", type=int, default=100, help="Maximum turns")
    parser.add_argument("--daemon", action="store_true", help="Run in daemon mode")
    parser.add_argument("--git", action="store_true", help="Enable git (ignored in simple runner)")

    args = parser.parse_args()

    # Validate project path exists
    if not os.path.exists(args.project_path):
        print(f"[ERROR] Project path does not exist: {args.project_path}", file=sys.stderr)
        sys.exit(1)

    # Create and run
    runner = SimpleSDLCRunner(
        project_path=args.project_path,
        max_turns=args.max_turns,
        daemon=args.daemon
    )

    runner.run()

    sys.exit(0)


if __name__ == "__main__":
    main()
