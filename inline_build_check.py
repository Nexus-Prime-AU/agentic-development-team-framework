#!/usr/bin/env python3
"""
Inline Build Verification - Tests everything directly in one script
"""

import sys
import os
import py_compile
from pathlib import Path

# Setup
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

print("\n" + "="*70)
print("AUTONOMOUS SDLC FRAMEWORK - BUILD VERIFICATION")
print("="*70 + "\n")

errors = []
warnings = []
checks_passed = 0

# TEST 1: Python Syntax
print("1. Checking Python syntax...")
py_files = [f for f in PROJECT_ROOT.rglob("*.py") if '__pycache__' not in str(f)]
print(f"   Found {len(py_files)} Python files")

for py_file in py_files:
    try:
        py_compile.compile(str(py_file), doraise=True)
    except Exception as e:
        errors.append(f"Syntax error in {py_file.relative_to(PROJECT_ROOT)}: {e}")

if not errors:
    print("   ✅ All Python files compile successfully")
    checks_passed += 1
else:
    print(f"   ❌ {len(errors)} syntax errors found")

# TEST 2: Directory Structure
print("\n2. Checking directory structure...")
required_dirs = [
    "src", "src/agents", "src/orchestration", "src/communication",
    "src/config", "src/context", "src/error_handling", "src/git",
    "src/monitoring", "src/requirements", "src/utils", "tests", "config"
]

missing_dirs = []
for dir_path in required_dirs:
    if not (PROJECT_ROOT / dir_path).is_dir():
        missing_dirs.append(dir_path)

if not missing_dirs:
    print(f"   ✅ All {len(required_dirs)} required directories present")
    checks_passed += 1
else:
    errors.append(f"Missing directories: {missing_dirs}")
    print(f"   ❌ Missing {len(missing_dirs)} directories")

# TEST 3: __init__.py Files
print("\n3. Checking package structure...")
package_dirs = [
    "src", "src/agents", "src/orchestration", "src/communication",
    "src/config", "src/context", "src/error_handling", "src/git",
    "src/monitoring", "src/requirements", "src/utils"
]

missing_inits = []
for pkg_dir in package_dirs:
    init_file = PROJECT_ROOT / pkg_dir / "__init__.py"
    if not init_file.exists():
        missing_inits.append(f"{pkg_dir}/__init__.py")

if not missing_inits:
    print(f"   ✅ All {len(package_dirs)} __init__.py files present")
    checks_passed += 1
else:
    errors.append(f"Missing __init__.py files: {missing_inits}")
    print(f"   ❌ Missing {len(missing_inits)} __init__.py files")

# TEST 4: Requirements
print("\n4. Checking requirements.txt...")
req_file = PROJECT_ROOT / "requirements.txt"
if req_file.exists():
    with open(req_file) as f:
        reqs = [l.strip() for l in f if l.strip() and not l.startswith('#')]
    print(f"   ✅ Found {len(reqs)} dependencies in requirements.txt")
    checks_passed += 1
else:
    errors.append("requirements.txt not found")
    print("   ❌ requirements.txt not found")

# TEST 5: Configuration Files
print("\n5. Checking configuration files...")
config_ok = True
if not (PROJECT_ROOT / "config" / "config.yaml").exists():
    errors.append("config/config.yaml not found")
    config_ok = False
if not (PROJECT_ROOT / "config" / "agents_mapping.yaml").exists():
    errors.append("config/agents_mapping.yaml not found")
    config_ok = False

if config_ok:
    print("   ✅ Configuration files present")
    checks_passed += 1
else:
    print("   ❌ Configuration files missing")

# TEST 6: Critical Imports
print("\n6. Testing critical module imports...")
imports_ok = True
critical_imports = [
    "src.orchestration.sdlc_manager",
    "src.agents.agent_factory",
    "src.communication.message_bus",
    "src.agents.base_agent",
    "src.config.config_loader",
    "src.context.context_manager",
]

for module_name in critical_imports:
    try:
        __import__(module_name)
        print(f"   ✓ {module_name}")
    except Exception as e:
        errors.append(f"Import failed {module_name}: {e}")
        imports_ok = False
        print(f"   ✗ {module_name}: {e}")

if imports_ok:
    print("   ✅ All critical modules import successfully")
    checks_passed += 1
else:
    print("   ❌ Some imports failed")

# TEST 7: Config Loading
print("\n7. Testing configuration loading...")
try:
    from src.config.config_loader import load_config
    config = load_config()
    print(f"   ✅ Configuration loaded successfully")
    print(f"      Working dir: {config.framework.working_directory}")
    checks_passed += 1
except Exception as e:
    errors.append(f"Config load failed: {e}")
    print(f"   ❌ Failed to load configuration: {e}")

# TEST 8: Agent Wrappers
print("\n8. Checking agent wrapper implementations...")
wrappers_ok = True
try:
    from src.agents.product_specialist_agent import ProductSpecialistAgent
    from src.agents.lead_developer_agent import LeadDeveloperAgent
    from src.agents.developer_agent import DeveloperAgent
    from src.agents.code_reviewer_agent import CodeReviewerAgent
    from src.agents.tester_agent import TesterAgent
    from src.agents.qa_agent import QAAgent
    from src.agents.base_agent import AgentWrapper

    wrappers = [
        ProductSpecialistAgent, LeadDeveloperAgent, DeveloperAgent,
        CodeReviewerAgent, TesterAgent, QAAgent
    ]

    for wrapper in wrappers:
        if not issubclass(wrapper, AgentWrapper):
            wrappers_ok = False
            errors.append(f"{wrapper.__name__} doesn't inherit from AgentWrapper")

    if wrappers_ok:
        print(f"   ✅ All {len(wrappers)} agent wrappers valid")
        checks_passed += 1
    else:
        print("   ❌ Some agent wrappers invalid")

except Exception as e:
    errors.append(f"Agent wrapper check failed: {e}")
    print(f"   ❌ Failed to check agent wrappers: {e}")

# SUMMARY
print("\n" + "="*70)
print("BUILD VERIFICATION SUMMARY")
print("="*70)
print(f"\nChecks Passed: {checks_passed}/8")
print(f"Errors Found: {len(errors)}")
print(f"Warnings: {len(warnings)}")

if errors:
    print("\n❌ ERRORS:")
    for i, error in enumerate(errors, 1):
        print(f"  {i}. {error}")

if warnings:
    print("\n⚠️  WARNINGS:")
    for i, warning in enumerate(warnings, 1):
        print(f"  {i}. {warning}")

print("\n" + "="*70)
if len(errors) == 0 and checks_passed == 8:
    print("✅ BUILD SUCCESSFUL - Ready for QA")
    print("="*70 + "\n")
    sys.exit(0)
else:
    print("❌ BUILD FAILED - Issues must be resolved")
    print("="*70 + "\n")
    sys.exit(1)
