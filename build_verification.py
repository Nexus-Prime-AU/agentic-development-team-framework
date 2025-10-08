#!/usr/bin/env python3
"""
Build Verification Script for Autonomous SDLC Framework
Comprehensive validation of Python codebase
"""

import sys
import os
import py_compile
import importlib.util
from pathlib import Path
from typing import List, Tuple, Dict
import subprocess

class BuildVerifier:
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.success_count = 0
        self.total_checks = 0

    def log_success(self, message: str):
        """Log successful check"""
        print(f"✅ {message}")
        self.success_count += 1
        self.total_checks += 1

    def log_error(self, message: str):
        """Log error"""
        print(f"❌ {message}")
        self.errors.append(message)
        self.total_checks += 1

    def log_warning(self, message: str):
        """Log warning"""
        print(f"⚠️  {message}")
        self.warnings.append(message)

    def verify_python_syntax(self) -> bool:
        """Verify Python syntax for all .py files"""
        print("\n" + "="*60)
        print("1. PYTHON SYNTAX VALIDATION")
        print("="*60)

        py_files = list(self.project_root.rglob("*.py"))

        if not py_files:
            self.log_error("No Python files found!")
            return False

        print(f"Found {len(py_files)} Python files to validate...\n")

        syntax_errors = []
        for py_file in py_files:
            try:
                py_compile.compile(str(py_file), doraise=True)
                print(f"  ✓ {py_file.relative_to(self.project_root)}")
            except py_compile.PyCompileError as e:
                syntax_errors.append((py_file, str(e)))
                print(f"  ✗ {py_file.relative_to(self.project_root)}: {e}")

        if syntax_errors:
            self.log_error(f"Syntax errors found in {len(syntax_errors)} file(s)")
            for file, error in syntax_errors:
                self.log_error(f"  {file.relative_to(self.project_root)}: {error}")
            return False
        else:
            self.log_success(f"All {len(py_files)} Python files compiled successfully")
            return True

    def verify_imports(self) -> bool:
        """Verify critical module imports"""
        print("\n" + "="*60)
        print("2. MODULE IMPORT VALIDATION")
        print("="*60 + "\n")

        critical_imports = [
            ("src.orchestration.sdlc_manager", "SDLCManager"),
            ("src.agents.agent_factory", "AgentFactory"),
            ("src.communication.message_bus", "MessageBus"),
            ("src.agents.base_agent", "BaseAgent"),
            ("src.config.config_loader", "load_config"),
            ("src.context.context_manager", "ContextManager"),
            ("src.error_handling.error_detector", "ErrorDetector"),
            ("src.monitoring.metrics_collector", "MetricsCollector"),
            ("src.git.git_manager", "GitManager"),
        ]

        all_success = True
        sys.path.insert(0, str(self.project_root))

        for module_path, class_name in critical_imports:
            try:
                module = importlib.import_module(module_path)
                if hasattr(module, class_name):
                    print(f"  ✓ {module_path}.{class_name}")
                else:
                    self.log_error(f"Module {module_path} missing {class_name}")
                    all_success = False
            except Exception as e:
                self.log_error(f"Failed to import {module_path}: {e}")
                all_success = False

        if all_success:
            self.log_success(f"All {len(critical_imports)} critical modules imported successfully")

        return all_success

    def verify_requirements(self) -> bool:
        """Verify requirements.txt is valid"""
        print("\n" + "="*60)
        print("3. REQUIREMENTS VALIDATION")
        print("="*60 + "\n")

        req_file = self.project_root / "requirements.txt"

        if not req_file.exists():
            self.log_error("requirements.txt not found!")
            return False

        try:
            with open(req_file, 'r') as f:
                requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

            print(f"Found {len(requirements)} dependencies in requirements.txt")

            # Basic validation - check for obvious issues
            for req in requirements:
                if not req:
                    continue
                if '>=' in req or '==' in req or '<=' in req:
                    pkg_name = req.split('>')[0].split('=')[0].split('<')[0]
                    print(f"  ✓ {req}")
                else:
                    self.log_warning(f"Requirement without version specifier: {req}")

            self.log_success(f"Requirements file validated ({len(requirements)} packages)")
            return True

        except Exception as e:
            self.log_error(f"Failed to parse requirements.txt: {e}")
            return False

    def verify_config_files(self) -> bool:
        """Verify configuration files exist and are valid"""
        print("\n" + "="*60)
        print("4. CONFIGURATION FILE VALIDATION")
        print("="*60 + "\n")

        config_files = [
            "sdlc_config.yaml",
            ".env.example",
        ]

        all_found = True
        for config_file in config_files:
            config_path = self.project_root / config_file
            if config_path.exists():
                print(f"  ✓ {config_file} exists")
            else:
                self.log_warning(f"{config_file} not found (may be optional)")

        # Try to load config
        try:
            sys.path.insert(0, str(self.project_root))
            from src.config.config_loader import load_config
            config = load_config()
            self.log_success("Configuration loaded successfully")
            return True
        except Exception as e:
            self.log_error(f"Failed to load configuration: {e}")
            return False

    def verify_directory_structure(self) -> bool:
        """Verify expected directory structure exists"""
        print("\n" + "="*60)
        print("5. DIRECTORY STRUCTURE VALIDATION")
        print("="*60 + "\n")

        required_dirs = [
            "src",
            "src/agents",
            "src/orchestration",
            "src/communication",
            "src/config",
            "src/context",
            "src/error_handling",
            "src/git",
            "src/monitoring",
            "src/requirements",
            "src/utils",
            "tests",
        ]

        all_found = True
        for dir_path in required_dirs:
            full_path = self.project_root / dir_path
            if full_path.exists() and full_path.is_dir():
                print(f"  ✓ {dir_path}/")
            else:
                self.log_error(f"Required directory missing: {dir_path}/")
                all_found = False

        if all_found:
            self.log_success(f"All {len(required_dirs)} required directories present")

        return all_found

    def verify_init_files(self) -> bool:
        """Verify __init__.py files exist in packages"""
        print("\n" + "="*60)
        print("6. PACKAGE __init__.py VALIDATION")
        print("="*60 + "\n")

        package_dirs = [
            "src",
            "src/agents",
            "src/orchestration",
            "src/communication",
            "src/config",
            "src/context",
            "src/error_handling",
            "src/git",
            "src/monitoring",
            "src/requirements",
            "src/utils",
        ]

        all_found = True
        for pkg_dir in package_dirs:
            init_file = self.project_root / pkg_dir / "__init__.py"
            if init_file.exists():
                print(f"  ✓ {pkg_dir}/__init__.py")
            else:
                self.log_error(f"Missing __init__.py in {pkg_dir}/")
                all_found = False

        if all_found:
            self.log_success(f"All {len(package_dirs)} package __init__.py files present")

        return all_found

    def run_verification_script(self) -> bool:
        """Run the existing verify_agents.py script"""
        print("\n" + "="*60)
        print("7. AGENT VERIFICATION SCRIPT")
        print("="*60 + "\n")

        verify_script = self.project_root / "verify_agents.py"

        if not verify_script.exists():
            self.log_warning("verify_agents.py not found, skipping")
            return True

        try:
            # Run the verification script
            result = subprocess.run(
                [sys.executable, str(verify_script)],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=30
            )

            print(result.stdout)

            if result.returncode == 0:
                self.log_success("Agent verification script passed")
                return True
            else:
                self.log_error(f"Agent verification script failed with code {result.returncode}")
                if result.stderr:
                    print(f"Error output: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            self.log_error("Agent verification script timed out")
            return False
        except Exception as e:
            self.log_error(f"Failed to run agent verification: {e}")
            return False

    def generate_report(self) -> str:
        """Generate build verification report"""
        print("\n" + "="*60)
        print("BUILD VERIFICATION SUMMARY")
        print("="*60 + "\n")

        success_rate = (self.success_count / self.total_checks * 100) if self.total_checks > 0 else 0

        report = []
        report.append("# Build Verification Report")
        report.append("")
        report.append(f"**Generated**: {__import__('datetime').datetime.now().isoformat()}")
        report.append(f"**Project Root**: {self.project_root}")
        report.append("")
        report.append("## Summary")
        report.append("")
        report.append(f"- **Total Checks**: {self.total_checks}")
        report.append(f"- **Passed**: {self.success_count}")
        report.append(f"- **Failed**: {len(self.errors)}")
        report.append(f"- **Warnings**: {len(self.warnings)}")
        report.append(f"- **Success Rate**: {success_rate:.1f}%")
        report.append("")

        if not self.errors:
            report.append("## ✅ BUILD SUCCESSFUL")
            report.append("")
            report.append("All validation checks passed. The codebase is ready for QA testing.")
        else:
            report.append("## ❌ BUILD FAILED")
            report.append("")
            report.append("### Errors Found:")
            report.append("")
            for i, error in enumerate(self.errors, 1):
                report.append(f"{i}. {error}")
            report.append("")

        if self.warnings:
            report.append("## ⚠️ Warnings")
            report.append("")
            for i, warning in enumerate(self.warnings, 1):
                report.append(f"{i}. {warning}")
            report.append("")

        report.append("## Validation Steps Performed")
        report.append("")
        report.append("1. **Python Syntax Validation** - Compiled all .py files")
        report.append("2. **Module Import Validation** - Verified critical imports")
        report.append("3. **Requirements Validation** - Checked dependencies")
        report.append("4. **Configuration Validation** - Loaded config files")
        report.append("5. **Directory Structure** - Verified project layout")
        report.append("6. **Package Structure** - Checked __init__.py files")
        report.append("7. **Agent Verification** - Ran verify_agents.py script")
        report.append("")

        return "\n".join(report)

    def run_all_checks(self) -> bool:
        """Run all verification checks"""
        print("\n" + "🔍 STARTING BUILD VERIFICATION FOR AUTONOMOUS SDLC FRAMEWORK")
        print("="*60 + "\n")

        checks = [
            self.verify_directory_structure,
            self.verify_init_files,
            self.verify_python_syntax,
            self.verify_requirements,
            self.verify_config_files,
            self.verify_imports,
            self.run_verification_script,
        ]

        all_passed = True
        for check in checks:
            try:
                if not check():
                    all_passed = False
            except Exception as e:
                self.log_error(f"Check {check.__name__} failed with exception: {e}")
                all_passed = False

        return all_passed


def main():
    """Main entry point"""
    project_root = Path(__file__).parent
    verifier = BuildVerifier(str(project_root))

    # Run all checks
    build_passed = verifier.run_all_checks()

    # Generate report
    report = verifier.generate_report()

    # Save report
    issues_dir = project_root / "issues" / "issue-001-autonomous-sdlc-framework"
    issues_dir.mkdir(parents=True, exist_ok=True)

    report_file = issues_dir / "build-verification.md"
    with open(report_file, 'w') as f:
        f.write(report)

    print(report)
    print(f"\n📄 Report saved to: {report_file}")

    # Exit with appropriate code
    if build_passed:
        print("\n" + "="*60)
        print("✅ BUILD SUCCESSFUL - Ready for QA")
        print("="*60)
        sys.exit(0)
    else:
        print("\n" + "="*60)
        print("❌ BUILD FAILED - Issues found (see above)")
        print("="*60)
        sys.exit(1)


if __name__ == "__main__":
    main()
