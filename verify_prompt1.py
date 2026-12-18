#!/usr/bin/env python
"""Verify PROMPT 1 implementation."""
import sys
import os
import subprocess

src_dir = os.path.join(os.path.dirname(__file__), "src")
tests_dir = os.path.join(os.path.dirname(__file__), "tests")

# Add src to path
sys.path.insert(0, src_dir)

print("=" * 60)
print("PROMPT 1 Verification")
print("=" * 60)

# 1. Compile check
print("\n1. Running: python -m compileall -q src")
try:
    result = subprocess.run(
        [sys.executable, "-m", "compileall", "-q", src_dir],
        capture_output=True, text=True, cwd=os.path.dirname(__file__)
    )
    if result.returncode == 0:
        print("   PASS: compileall succeeded")
    else:
        print(f"   FAIL: compileall failed: {result.stderr}")
except Exception as e:
    print(f"   ERROR: {e}")

# 2. Schema tests
test_file = os.path.join(tests_dir, "test_schemas.py") if os.path.exists(tests_dir) else None
print(f"\n2. Checking for test file: {test_file}")
if test_file and os.path.exists(test_file):
    print("   Running: pytest -q tests/test_schemas.py")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", test_file],
            capture_output=True, text=True, cwd=os.path.dirname(__file__)
        )
        print(f"   Output: {result.stdout}")
        if result.returncode == 0:
            print("   PASS: pytest succeeded")
        else:
            print(f"   FAIL: pytest failed: {result.stderr}")
    except Exception as e:
        print(f"   ERROR: {e}")
else:
    print("   SKIP: test file not found")

# 3. Verify key imports
print("\n3. Verifying key module imports...")
try:
    from config import settings
    print("   PASS: src/config.py imports OK")
    print(f"   Fast model: {settings.gemini_fast_model}")
    print(f"   Reasoning model: {settings.gemini_reasoning_model}")
except Exception as e:
    print(f"   FAIL: src/config.py import error: {e}")

try:
    from schemas import SourceDocument, ChunkRecord, CustomerSignal, EvidenceItem, Hypothesis, TelemetryMetrics
    print("   PASS: src/schemas.py imports OK")
except Exception as e:
    print(f"   FAIL: src/schemas.py import error: {e}")

try:
    from db import initialize_database, execute, executemany
    print("   PASS: src/db.py imports OK")
except Exception as e:
    print(f"   FAIL: src/db.py import error: {e}")

# 4. Check .env.example and .gitignore
print("\n4. Checking configuration files...")
if os.path.exists(".env.example"):
    with open(".env.example", "r") as f:
        content = f.read()
    if "GEMINI_API_KEY" in content and "GEMINI_FAST_MODEL" in content:
        print("   PASS: .env.example exists with placeholders")
    else:
        print("   FAIL: .env.example missing expected fields")
else:
    print("   FAIL: .env.example not found")

if os.path.exists(".gitignore"):
    with open(".gitignore", "r") as f:
        content = f.read()
    required = [".env", ".venv/", "__pycache__/", ".pytest_cache/", ".ruff_cache/", "*.sqlite", "*.db", "data/exports/"]
    missing = [r for r in required if r not in content]
    if not missing:
        print("   PASS: .gitignore excludes required patterns")
    else:
        print(f"   FAIL: .gitignore missing: {missing}")

# 5. Check pyproject.toml
print("\n5. Checking pyproject.toml...")
if os.path.exists("pyproject.toml"):
    with open("pyproject.toml", "r") as f:
        content = f.read()
    if "ruff" in content and "pytest" in content:
        print("   PASS: pyproject.toml has ruff and pytest config")
    else:
        print("   FAIL: pyproject.toml missing ruff/pytest config")
else:
    print("   FAIL: pyproject.toml not found")

# 6. Check README
print("\n6. Checking README.md...")
if os.path.exists("README.md"):
    with open("README.md", "r") as f:
        content = f.read()
    if "Quickstart" in content or "quickstart" in content:
        print("   PASS: README.md has quickstart section")
    else:
        print("   INFO: README.md may not have quickstart section")
else:
    print("   FAIL: README.md not found")

# 7. Check __init__.py files
print("\n7. Checking package __init__.py files...")
for pkg in ["src"]:
    init_file = os.path.join(src_dir, pkg, "__init__.py")
    if os.path.exists(init_file):
        print(f"   PASS: {pkg}/__init__.py exists")
    else:
        print(f"   FAIL: {pkg}/__init__.py not found")

print("\n" + "=" * 60)
print("PROMPT 1 Verification Complete")
print("=" * 60)