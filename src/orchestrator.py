"""
SDLC Orchestrator

Coordinates the autonomous SDLC process using Claude Agent SDK agents.
"""

import anyio
import os
import time
import json
import logging
from pathlib import Path
from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock, ResultMessage
from src.agents.agent_configs import (
    get_product_specialist_config,
    get_lead_developer_config,
    get_developer_config,
    get_code_reviewer_config
)


class SDLCOrchestrator:
    """
    Orchestrates the autonomous SDLC process

    Workflow:
    1. Tanya (Product Specialist) creates PRD from requirements
    2. Cowboy (Lead Developer) breaks PRD into engineering tasks
    3. Developer implements all tasks and ensures build passes
    4. Colin (Code Reviewer) reviews the changes
    5. (Future) Terry creates tests
    6. (Future) Tony runs QA and captures screenshots
    """

    def __init__(
        self,
        target_dir: str,
        use_git: bool = True,
        max_turns: int = 50,
        anthropic_api_key: str = None
    ):
        self.target_dir = Path(target_dir)
        self.use_git = use_git
        self.max_turns = max_turns

        # All paths are now in the target directory
        self.requirements_dir = self.target_dir / "requirements"
        self.issues_dir = self.target_dir / "issues"
        self.logs_dir = self.target_dir / "logs"

        # Ensure directories exist
        self.issues_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)

        # Set API key
        if anthropic_api_key:
            os.environ['ANTHROPIC_API_KEY'] = anthropic_api_key

        # Turn tracking
        self.turns_used = 0
        self.active_agents = []
        self.all_agents_used = set()  # Track all unique agents used in SDLC

        # Metrics file path
        self.metrics_file = self.logs_dir / "metrics.json"

        # Logger - uses root logger configuration from run_sdlc.py
        self.logger = logging.getLogger(__name__)

    def _write_metrics(self):
        """Write current metrics to JSON file for web server polling."""
        try:
            metrics = {
                "turns_used": self.turns_used,
                "max_turns": self.max_turns,
                "active_agents": list(self.all_agents_used),  # Export list of all unique agents
                "current_agent": self.active_agents[-1] if self.active_agents else None
            }
            with open(self.metrics_file, 'w') as f:
                json.dump(metrics, f)
        except Exception as e:
            self.logger.debug(f"Failed to write metrics: {e}")

    async def run_sdlc(self, issue_number: str):
        """
        Run the complete SDLC for an issue

        Args:
            issue_number: The issue number to process
        """
        self.logger.info("="*80)
        self.logger.info(f"[STATUS] Starting SDLC for issue #{issue_number}")
        self.logger.info("="*80)

        try:
            # Phase 1: Product Specialist creates PRD
            self.logger.info("[PHASE] Requirements")
            self.logger.info("[AGENT] Tanya")
            self.logger.info("Product Specialist (Tanya) - Creating PRD...")
            self.active_agents = ["Tanya"]
            self.all_agents_used.add("Tanya")
            self._write_metrics()
            start_time = time.time()
            issue_title = await self._phase_create_prd(issue_number)
            duration_ms = int((time.time() - start_time) * 1000)
            self.logger.info(f'[TIMING] agent=Tanya task="Create PRD" duration_ms={duration_ms}')

            # Phase 2: Lead Developer creates engineering tasks
            self.logger.info("")
            self.logger.info("[PHASE] Planning")
            self.logger.info("[AGENT] Cowboy")
            self.logger.info("Lead Developer (Cowboy) - Creating engineering tasks...")
            self.active_agents = ["Cowboy"]
            self.all_agents_used.add("Cowboy")
            self._write_metrics()
            start_time = time.time()
            await self._phase_create_tasks(issue_number)
            duration_ms = int((time.time() - start_time) * 1000)
            self.logger.info(f'[TIMING] agent=Cowboy task="Create engineering tasks" duration_ms={duration_ms}')

            # Phase 3: Developer implements code
            self.logger.info("")
            self.logger.info("[PHASE] Development")
            self.logger.info("[AGENT] Developer")
            self.logger.info("Developer - Implementing code...")
            self.active_agents = ["Developer"]
            self.all_agents_used.add("Developer")
            self._write_metrics()
            start_time = time.time()
            await self._phase_implement_code(issue_number)
            duration_ms = int((time.time() - start_time) * 1000)
            self.logger.info(f'[TIMING] agent=Developer task="Implement code" duration_ms={duration_ms}')
            self.logger.info(f"[TURNS] used={self.turns_used} allocated={self.max_turns}")

            # Phase 4: Code Reviewer reviews changes (only if using git)
            if self.use_git:
                self.logger.info("")
                self.logger.info("[PHASE] Review")
                self.logger.info("[AGENT] Colin")
                self.logger.info("Code Reviewer (Colin) - Reviewing code...")
                self.active_agents = ["Colin"]
                self.all_agents_used.add("Colin")
                self._write_metrics()
                start_time = time.time()
                review_result = await self._phase_code_review(issue_number)
                duration_ms = int((time.time() - start_time) * 1000)
                self.logger.info(f'[TIMING] agent=Colin task="Code review" duration_ms={duration_ms}')
            else:
                self.logger.info("")
                self.logger.info("[STATUS] Skipping code review (git disabled)")
                review_result = "SKIPPED"

            self.logger.info("")
            self.logger.info("[PHASE] Complete")
            self.logger.info("[COMPLETE] SDLC finished successfully")
            self.active_agents = []
            self._write_metrics()
            self.logger.info("="*80)
            self.logger.info(f"SDLC Complete for Issue #{issue_number}")
            self.logger.info("="*80)

            self.logger.info(f"Review Result: {review_result}")

        except Exception as e:
            self.logger.error(f"[ERROR] SDLC Failed: {str(e)}")
            self.logger.error(f"SDLC Failed: {str(e)}")
            raise

    async def _phase_create_prd(self, issue_number: str) -> str:
        """Phase 1: Product Specialist creates PRD"""

        # Read requirements to get title
        req_path = self.requirements_dir / f"{issue_number}.txt"
        req_content = req_path.read_text()

        # Extract title (first line)
        title_line = req_content.split('\n')[0]
        issue_title = title_line.replace('Title:', '').strip()

        config = get_product_specialist_config()

        async with ClaudeSDKClient(options=config) as client:
            prompt = f"""Create a comprehensive Product Requirements Document (PRD) for issue #{issue_number}.

CRITICAL PATHS - Use these EXACT values in your tool calls:
- requirements_dir: "{self.requirements_dir}"
- issues_dir: "{self.issues_dir}"
- issue_number: "{issue_number}"
- issue_title: "{issue_title}"
- use_git: {str(self.use_git).lower()}

Step 1: Call read_requirements with:
  issue_number: "{issue_number}"
  requirements_dir: "{self.requirements_dir}"

Step 2: Call write_prd with:
  issue_number: "{issue_number}"
  issue_title: "{issue_title}"
  issues_dir: "{self.issues_dir}"
  use_git: {str(self.use_git).lower()}
  content: <your PRD content>

Make the PRD extremely detailed with all technical specifications.
{"The PRD will be automatically committed to git." if self.use_git else ""}"""

            await client.query(prompt)

            # Collect response
            response_text = ""
            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            response_text += block.text
                            # Log agent output to capture in logs
                            for line in block.text.split('\n'):
                                if line.strip():
                                    self.logger.info(f"[Tanya] {line}")

        self.logger.info(f"✅ PRD created for issue #{issue_number}")
        return issue_title

    async def _phase_create_tasks(self, issue_number: str):
        """Phase 2: Lead Developer creates engineering tasks"""

        config = get_lead_developer_config()

        async with ClaudeSDKClient(options=config) as client:
            prompt = f"""Read the PRD for issue #{issue_number} and break it down into specific engineering tasks.

CRITICAL PATHS - Use these EXACT values in your tool calls:
- issues_dir: "{self.issues_dir}"
- issue_number: "{issue_number}"
- use_git: {str(self.use_git).lower()}

Step 1: Call read_prd with:
  issue_number: "{issue_number}"
  issues_dir: "{self.issues_dir}"

Step 2: Call write_engineering_tasks with:
  issue_number: "{issue_number}"
  issues_dir: "{self.issues_dir}"
  use_git: {str(self.use_git).lower()}
  content: <your tasks content>

Create a comprehensive task breakdown that a developer can follow to implement everything.
{"The tasks will be automatically committed to git." if self.use_git else ""}"""

            await client.query(prompt)

            # Collect response
            response_text = ""
            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            response_text += block.text
                            # Log agent output to capture in logs
                            for line in block.text.split('\n'):
                                if line.strip():
                                    self.logger.info(f"[Cowboy] {line}")

        self.logger.info(f"✅ Engineering tasks created for issue #{issue_number}")

    async def _phase_implement_code(self, issue_number: str):
        """Phase 3: Developer implements code"""

        config = get_developer_config(str(self.target_dir), use_git=self.use_git, max_turns=self.max_turns)

        git_instructions = """2. Create a new git branch for this work (use git_create_branch)
3. Implement EVERY task in the list
4. After implementing, run npm run build and ensure it passes
5. If build fails, read errors, fix them, and rebuild until success
6. Once build passes, commit all changes with git_commit""" if self.use_git else """2. Implement EVERY task in the list
3. After implementing, run npm run build and ensure it passes
4. If build fails, read errors, fix them, and rebuild until success"""

        async with ClaudeSDKClient(options=config) as client:
            prompt = f"""Implement all engineering tasks for issue #{issue_number}.

CRITICAL PATHS - You MUST use these EXACT values:
- PROJECT_DIR: "{self.target_dir}"
- ISSUES_DIR: "{self.issues_dir}"
- ISSUE_NUMBER: "{issue_number}"

Step 1: Call read_engineering_tasks with:
  issue_number: "{issue_number}"
  issues_dir: "{self.issues_dir}"

{git_instructions}

When using ANY tool:
- write_file: path="{self.target_dir}/src/filename.ts" (MUST start with {self.target_dir}/)
- run_build: project_path="{self.target_dir}"
- run_command: cwd="{self.target_dir}"
- install_dependencies: project_path="{self.target_dir}"
- read_file: path="{self.target_dir}/src/filename.ts"

NEVER use relative paths. ALWAYS use absolute paths starting with {self.target_dir}/

Work autonomously. Fix any errors. Don't stop until the build passes.

Remember:
- All file writes: {self.target_dir}/src/...
- All commands: cwd="{self.target_dir}"
- Read tasks from: issues_dir="{self.issues_dir}"
{"- Use git_commit when everything works" if self.use_git else ""}

You have up to {self.max_turns} turns to complete this. Use them to iterate until perfect."""

            await client.query(prompt)

            # Collect response and count turns
            response_text = ""
            turn_count = 0
            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    turn_count += 1
                    # Log turn usage every 10 turns and update metrics
                    if turn_count % 10 == 0:
                        self.turns_used = turn_count
                        self._write_metrics()
                        self.logger.info(f"[TURNS] used={self.turns_used} allocated={self.max_turns}")

                    for block in message.content:
                        if isinstance(block, TextBlock):
                            response_text += block.text
                            # Log agent output to capture in logs
                            for line in block.text.split('\n'):
                                if line.strip():
                                    self.logger.info(f"[Developer] {line}")

            # Final turn count
            self.turns_used = turn_count
            self._write_metrics()

        self.logger.info(f"✅ Code implementation completed for issue #{issue_number}")

    async def _phase_code_review(self, issue_number: str) -> str:
        """Phase 4: Code Reviewer reviews changes"""

        config = get_code_reviewer_config(str(self.target_dir))

        async with ClaudeSDKClient(options=config) as client:
            prompt = f"""Review the code changes for issue #{issue_number}.

Use git_diff to see what changed.
Use read_file to review specific files in detail.

Repository path: {self.target_dir}

Provide a thorough code review checking:
- Security issues
- Code quality
- Best practices
- TypeScript type safety

End with either APPROVED or CHANGES_REQUESTED."""

            await client.query(prompt)

            # Collect response
            response_text = ""
            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            response_text += block.text
                            # Log agent output to capture in logs
                            for line in block.text.split('\n'):
                                if line.strip():
                                    self.logger.info(f"[Colin] {line}")

        # Determine approval from response
        if "APPROVED" in response_text:
            self.logger.info(f"✅ Code review APPROVED for issue #{issue_number}")
            return "APPROVED"
        else:
            self.logger.warning(f"⚠️  Code review requested CHANGES for issue #{issue_number}")
            return "CHANGES_REQUESTED"
