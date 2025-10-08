#!/usr/bin/env python3
"""
Manual Build Verification - Direct Python Execution
Runs all verification checks without bash dependencies
"""

import sys
import os
from pathlib import Path
import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Color output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(title):
    """Print section header"""
    print("\n" + "="*70)
    print(f"{BLUE}{title}{RESET}")
    print("="*70 + "\n")

def print_success(msg):
    """Print success message"""
    print(f"{GREEN}✅ {msg}{RESET}")

def print_error(msg):
    """Print error message"""
    print(f"{RED}❌ {msg}{RESET}")

def print_warning(msg):
    """Print warning message"""
    print(f"{YELLOW}⚠️  {msg}{RESET}")

def print_info(msg):
    """Print info message"""
    print(f"   {msg}")

class BuildVerificationReport:
    """Collects verification results"""
    def __init__(self):
        self.checks_passed = 0
        self.checks_failed = 0
        self.warnings = []
        self.errors = []
        self.sections = []

    def add_pass(self):
        self.checks_passed += 1

    def add_fail(self, error_msg):
        self.checks_failed += 1
        self.errors.append(error_msg)

    def add_warning(self, warning_msg):
        self.warnings.append(warning_msg)

    def add_section(self, name, passed):
        self.sections.append((name, passed))

    @property
    def total_checks(self):
        return self.checks_passed + self.checks_failed

    @property
    def success_rate(self):
        if self.total_checks == 0:
            return 0
        return (self.checks_passed / self.total_checks) * 100

    @property
    def build_passed(self):
        return self.checks_failed == 0

report = BuildVerificationReport()

def verify_python_files():
    """Verify all Python files compile"""
    print_header("1. PYTHON SYNTAX VALIDATION")

    import py_compile

    py_files = list(PROJECT_ROOT.rglob("*.py"))
    print_info(f"Found {len(py_files)} Python files to validate\n")

    syntax_errors = []
    for py_file in py_files:
        try:
            # Skip __pycache__ and venv directories
            if '__pycache__' in str(py_file) or 'venv' in str(py_file):
                continue

            py_compile.compile(str(py_file), doraise=True)
            print_info(f"✓ {py_file.relative_to(PROJECT_ROOT)}")
        except py_compile.PyCompileError as e:
            syntax_errors.append((py_file, str(e)))
            print_error(f"Syntax error in {py_file.relative_to(PROJECT_ROOT)}")
            print_info(f"  Error: {e}")

    if syntax_errors:
        report.add_fail(f"Syntax errors in {len(syntax_errors)} files")
        report.add_section("Python Syntax", False)
        return False
    else:
        print_success(f"All {len(py_files)} Python files compiled successfully")
        report.add_pass()
        report.add_section("Python Syntax", True)
        return True

def verify_directory_structure():
    """Verify required directories exist"""
    print_header("2. DIRECTORY STRUCTURE VALIDATION")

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
        "config",
    ]

    all_found = True
    for dir_path in required_dirs:
        full_path = PROJECT_ROOT / dir_path
        if full_path.exists() and full_path.is_dir():
            print_info(f"✓ {dir_path}/")
        else:
            print_error(f"Missing directory: {dir_path}/")
            all_found = False

    if all_found:
        print_success(f"All {len(required_dirs)} required directories present")
        report.add_pass()
        report.add_section("Directory Structure", True)
    else:
        report.add_fail("Missing required directories")
        report.add_section("Directory Structure", False)

    return all_found

def verify_init_files():
    """Verify __init__.py files exist"""
    print_header("3. PACKAGE __init__.py VALIDATION")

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
        init_file = PROJECT_ROOT / pkg_dir / "__init__.py"
        if init_file.exists():
            print_info(f"✓ {pkg_dir}/__init__.py")
        else:
            print_error(f"Missing: {pkg_dir}/__init__.py")
            all_found = False

    if all_found:
        print_success(f"All {len(package_dirs)} __init__.py files present")
        report.add_pass()
        report.add_section("Package Init Files", True)
    else:
        report.add_fail("Missing __init__.py files")
        report.add_section("Package Init Files", False)

    return all_found

def verify_requirements():
    """Verify requirements.txt"""
    print_header("4. REQUIREMENTS.TXT VALIDATION")

    req_file = PROJECT_ROOT / "requirements.txt"

    if not req_file.exists():
        print_error("requirements.txt not found!")
        report.add_fail("requirements.txt missing")
        report.add_section("Requirements", False)
        return False

    try:
        with open(req_file, 'r') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

        print_info(f"Found {len(requirements)} dependencies")

        for req in requirements:
            if not req:
                continue
            print_info(f"✓ {req}")

        print_success(f"Requirements file validated ({len(requirements)} packages)")
        report.add_pass()
        report.add_section("Requirements", True)
        return True

    except Exception as e:
        print_error(f"Failed to parse requirements.txt: {e}")
        report.add_fail(f"Requirements parse error: {e}")
        report.add_section("Requirements", False)
        return False

def verify_config_files():
    """Verify configuration files"""
    print_header("5. CONFIGURATION FILES VALIDATION")

    config_file = PROJECT_ROOT / "config" / "config.yaml"
    mapping_file = PROJECT_ROOT / "config" / "agents_mapping.yaml"

    config_ok = True

    if config_file.exists():
        print_info(f"✓ config/config.yaml exists")
    else:
        print_error("config/config.yaml missing")
        config_ok = False

    if mapping_file.exists():
        print_info(f"✓ config/agents_mapping.yaml exists")
    else:
        print_error("config/agents_mapping.yaml missing")
        config_ok = False

    # Try to load config
    try:
        from src.config.config_loader import load_config
        config = load_config()
        print_success("Configuration loaded successfully")
        print_info(f"  Working directory: {config.framework.working_directory}")
        print_info(f"  Agent definitions: {config.agents.definitions_path}")
        report.add_pass()
        report.add_section("Configuration", True)
        return True
    except Exception as e:
        print_error(f"Failed to load configuration: {e}")
        report.add_fail(f"Config load error: {e}")
        report.add_section("Configuration", False)
        return False

def verify_critical_imports():
    """Verify critical module imports"""
    print_header("6. CRITICAL MODULE IMPORTS VALIDATION")

    critical_modules = [
        ("src.orchestration.sdlc_manager", "SDLCManager"),
        ("src.agents.agent_factory", "AgentFactory"),
        ("src.communication.message_bus", "MessageBus"),
        ("src.agents.base_agent", "BaseAgent"),
        ("src.agents.agent_loader", "AgentLoader"),
        ("src.config.config_loader", "load_config"),
        ("src.context.context_manager", "ContextManager"),
        ("src.error_handling.error_detector", "ErrorDetector"),
        ("src.monitoring.metrics_collector", "MetricsCollector"),
        ("src.git.git_manager", "GitManager"),
    ]

    all_success = True

    for module_path, class_name in critical_modules:
        try:
            import importlib
            module = importlib.import_module(module_path)
            if hasattr(module, class_name):
                print_info(f"✓ {module_path}.{class_name}")
            else:
                print_error(f"Module {module_path} missing {class_name}")
                all_success = False
        except Exception as e:
            print_error(f"Failed to import {module_path}: {e}")
            all_success = False

    if all_success:
        print_success(f"All {len(critical_modules)} critical modules imported successfully")
        report.add_pass()
        report.add_section("Critical Imports", True)
    else:
        report.add_fail("Failed to import critical modules")
        report.add_section("Critical Imports", False)

    return all_success

def verify_agent_wrappers():
    """Verify agent wrapper implementations"""
    print_header("7. AGENT WRAPPER IMPLEMENTATIONS")

    try:
        from src.agents.product_specialist_agent import ProductSpecialistAgent
        from src.agents.lead_developer_agent import LeadDeveloperAgent
        from src.agents.developer_agent import DeveloperAgent
        from src.agents.code_reviewer_agent import CodeReviewerAgent
        from src.agents.tester_agent import TesterAgent
        from src.agents.qa_agent import QAAgent
        from src.agents.base_agent import AgentWrapper

        wrappers = [
            ('ProductSpecialistAgent', ProductSpecialistAgent),
            ('LeadDeveloperAgent', LeadDeveloperAgent),
            ('DeveloperAgent', DeveloperAgent),
            ('CodeReviewerAgent', CodeReviewerAgent),
            ('TesterAgent', TesterAgent),
            ('QAAgent', QAAgent),
        ]

        all_valid = True
        for name, wrapper_class in wrappers:
            is_subclass = issubclass(wrapper_class, AgentWrapper)
            has_execute = hasattr(wrapper_class, 'execute_task')

            if is_subclass and has_execute:
                print_info(f"✓ {name}")
            else:
                print_error(f"Invalid implementation: {name}")
                all_valid = False

        if all_valid:
            print_success(f"All {len(wrappers)} agent wrappers validated")
            report.add_pass()
            report.add_section("Agent Wrappers", True)
        else:
            report.add_fail("Invalid agent wrapper implementations")
            report.add_section("Agent Wrappers", False)

        return all_valid

    except Exception as e:
        print_error(f"Failed to verify agent wrappers: {e}")
        report.add_fail(f"Agent wrapper error: {e}")
        report.add_section("Agent Wrappers", False)
        return False

def run_agent_verification():
    """Run the verify_agents.py script"""
    print_header("8. AGENT SYSTEM VERIFICATION")

    verify_script = PROJECT_ROOT / "verify_agents.py"

    if not verify_script.exists():
        print_warning("verify_agents.py not found, skipping")
        report.add_warning("verify_agents.py not found")
        return True

    try:
        # Import and run directly
        import importlib.util
        spec = importlib.util.spec_from_file_location("verify_agents", verify_script)
        verify_module = importlib.util.module_from_spec(spec)

        print_info("Running agent verification script...\n")

        # Capture stdout
        import io
        from contextlib import redirect_stdout

        f = io.StringIO()
        try:
            with redirect_stdout(f):
                spec.loader.exec_module(verify_module)
                result = verify_module.main()
        except SystemExit as e:
            result = e.code

        output = f.getvalue()
        print(output)

        if result == 0:
            print_success("Agent verification passed")
            report.add_pass()
            report.add_section("Agent Verification", True)
            return True
        else:
            print_error("Agent verification failed")
            report.add_fail("Agent verification script failed")
            report.add_section("Agent Verification", False)
            return False

    except Exception as e:
        print_error(f"Error running agent verification: {e}")
        import traceback
        traceback.print_exc()
        report.add_fail(f"Agent verification error: {e}")
        report.add_section("Agent Verification", False)
        return False

def generate_report():
    """Generate final build report"""
    print_header("BUILD VERIFICATION SUMMARY")

    # Console summary
    print(f"Total Checks: {report.total_checks}")
    print(f"Passed: {GREEN}{report.checks_passed}{RESET}")
    print(f"Failed: {RED}{report.checks_failed}{RESET}")
    print(f"Warnings: {YELLOW}{len(report.warnings)}{RESET}")
    print(f"Success Rate: {report.success_rate:.1f}%\n")

    # Section results
    print("Verification Sections:")
    for section_name, passed in report.sections:
        status = f"{GREEN}✅{RESET}" if passed else f"{RED}❌{RESET}"
        print(f"  {status} {section_name}")

    # Build markdown report
    report_lines = [
        "# Build Verification Report",
        "",
        f"**Generated**: {datetime.datetime.now().isoformat()}",
        f"**Project**: Autonomous SDLC Framework",
        f"**Location**: {PROJECT_ROOT}",
        "",
        "## Executive Summary",
        "",
        f"- **Total Checks**: {report.total_checks}",
        f"- **Passed**: {report.checks_passed}",
        f"- **Failed**: {report.checks_failed}",
        f"- **Warnings**: {len(report.warnings)}",
        f"- **Success Rate**: {report.success_rate:.1f}%",
        "",
    ]

    if report.build_passed:
        report_lines.extend([
            "## ✅ BUILD SUCCESSFUL",
            "",
            "All validation checks passed. The codebase is ready for QA testing.",
            "",
        ])
    else:
        report_lines.extend([
            "## ❌ BUILD FAILED",
            "",
            "The following issues were found:",
            "",
        ])
        for i, error in enumerate(report.errors, 1):
            report_lines.append(f"{i}. {error}")
        report_lines.append("")

    if report.warnings:
        report_lines.extend([
            "## ⚠️ Warnings",
            "",
        ])
        for i, warning in enumerate(report.warnings, 1):
            report_lines.append(f"{i}. {warning}")
        report_lines.append("")

    report_lines.extend([
        "## Verification Sections",
        "",
    ])

    for section_name, passed in report.sections:
        status = "✅ PASSED" if passed else "❌ FAILED"
        report_lines.append(f"- **{section_name}**: {status}")

    report_lines.extend([
        "",
        "## Verification Steps Performed",
        "",
        "1. **Python Syntax Validation** - Compiled all .py files",
        "2. **Directory Structure** - Verified project layout",
        "3. **Package Structure** - Checked __init__.py files",
        "4. **Requirements** - Validated dependencies",
        "5. **Configuration** - Loaded config files",
        "6. **Critical Imports** - Verified core module imports",
        "7. **Agent Wrappers** - Validated agent implementations",
        "8. **Agent Verification** - Ran comprehensive agent tests",
        "",
        "## Next Steps",
        "",
    ])

    if report.build_passed:
        report_lines.extend([
            "✅ **Ready for QA Testing**",
            "",
            "The build verification has passed successfully. The codebase is ready for:",
            "- Tony's comprehensive QA testing",
            "- Integration testing",
            "- End-to-end testing",
            "- Production deployment preparation",
        ])
    else:
        report_lines.extend([
            "❌ **Build Issues Must Be Resolved**",
            "",
            "Before proceeding to QA, the following must be addressed:",
            "- Fix all syntax errors",
            "- Resolve import issues",
            "- Ensure all required files are present",
            "- Verify configuration is valid",
        ])

    report_content = "\n".join(report_lines)

    # Save report
    issues_dir = PROJECT_ROOT / "issues" / "issue-001-autonomous-sdlc-framework"
    issues_dir.mkdir(parents=True, exist_ok=True)

    report_file = issues_dir / "build-verification.md"
    with open(report_file, 'w') as f:
        f.write(report_content)

    print(f"\n📄 Report saved to: {report_file}")

    return report_content

def main():
    """Main verification entry point"""
    print(f"\n{BLUE}{'='*70}")
    print("🔍 AUTONOMOUS SDLC FRAMEWORK - BUILD VERIFICATION")
    print(f"{'='*70}{RESET}\n")

    # Run all verification steps
    verify_directory_structure()
    verify_init_files()
    verify_python_files()
    verify_requirements()
    verify_config_files()
    verify_critical_imports()
    verify_agent_wrappers()
    run_agent_verification()

    # Generate report
    report_content = generate_report()

    # Final status
    print("\n" + "="*70)
    if report.build_passed:
        print(f"{GREEN}✅ BUILD SUCCESSFUL - Ready for QA{RESET}")
        print("="*70 + "\n")
        return 0
    else:
        print(f"{RED}❌ BUILD FAILED - Issues found (see above){RESET}")
        print("="*70 + "\n")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
