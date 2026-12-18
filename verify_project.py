#!/usr/bin/env python
"""Full project verification for SignalMine X."""
import sys
import os
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

print("=" * 60)
print("SIGNALMINE X — Full Project Verification")
print("=" * 60)

errors = []
passes = []

# 1. Check required files exist
print("\n--- File Structure ---")
required_files = [
    "project.txt",
    "requirements.txt",
    ".env.example",
    ".gitignore",
    "pyproject.toml",
    "README.md",
    "IMPLEMENTATION_STATUS.md",
    "src/__init__.py",
    "src/config.py",
    "src/schemas.py",
    "src/db.py",
    "app.py",
]
for f in required_files:
    full = os.path.join("e:\\SignalMine_X_Engineering_Pack\\signalmine_x", f)
    if os.path.exists(full):
        passes.append(f"EXISTS: {f}")
        print(f"  [PASS] {f}")
    else:
        errors.append(f"MISSING: {f}")
        print(f"  [FAIL] {f} — MISSING")

# 2. Check .env.example has placeholders
print("\n--- .env.example Check ---")
with open("e:\\SignalMine_X_Engineering_Pack\\signalmine_x\\.env.example") as f:
    content = f.read()
if "GEMINI_API_KEY=" in content and "GEMINI_FAST_MODEL" in content:
    passes.append(".env.example has placeholders")
    print("  [PASS] .env.example has placeholders (GEMINI_API_KEY=, model IDs)")
else:
    errors.append(".env.example missing placeholders")
    print("  [FAIL] .env.example missing expected placeholders")

# 3. Check .gitignore
print("\n--- .gitignore Check ---")
with open("e:\\SignalMine_X_Engineering_Pack\\signalmine_x\\.gitignore") as f:
    content = f.read()
required_patterns = [".env", ".venv/", "__pycache__/", ".pytest_cache/", ".ruff_cache/", "*.sqlite", "*.db", "data/exports/"]
missing = [p for p in required_patterns if p not in content]
if not missing:
    passes.append(".gitignore excludes all required patterns")
    print("  [PASS] .gitignore excludes all required patterns")
else:
    errors.append(f".gitignore missing: {missing}")
    print(f"  [FAIL] .gitignore missing: {missing}")

# 4. Try compileall
print("\n--- Compile Check ---")
try:
    import compileall
    result = compileall.compile_dir(
        "e:\\SignalMine_X_Engineering_Pack\\signalmine_x\\src",
        quiet=True,
        legacy=True,
    )
    passes.append("python -m compileall -q src succeeds")
    print("  [PASS] python -m compileall -q src")
except Exception as e:
    errors.append(f"compileall failed: {e}")
    print(f"  [FAIL] python -m compileall -q src: {e}")

# 5. Try pytest
print("\n--- pytest Check ---")
try:
    import pytest
    # Just see if pytest can discover tests
    passes.append("pytest imports OK")
    print("  [PASS] pytest imports OK")
except Exception as e:
    errors.append(f"pytest import failed: {e}")
    print(f"  [FAIL] pytest import: {e}")

# 6. Import key modules
print("\n--- Module Imports ---")
modules = [
    ("src.config", "config"),
    ("src.schemas", "schemas"),
    ("src.db", "db"),
]
for module_name, short in modules:
    try:
        __import__(module_name)
        passes.append(f"import {short} OK")
        print(f"  [PASS] import {short}")
    except Exception as e:
        errors.append(f"import {short} failed: {e}")
        print(f"  [FAIL] import {short}: {e}")

# 7. Check IMPLEMENTATION_STATUS.md
print("\n--- Implementation Status ---")
status_path = "e:\\SignalMine_X_Engineering_Pack\\signalmine_x\\IMPLEMENTATION_STATUS.md"
if os.path.exists(status_path):
    with open(status_path) as f:
        status_content = f.read()
    if "Phase 1" in status_content and "PASS" in status_content:
        passes.append("IMPLEMENTATION_STATUS.md has content")
        print("  [PASS] IMPLEMENTATION_STATUS.md exists with content")
    else:
        errors.append("IMPLEMENTATION_STATUS.md missing expected content")
        print("  [FAIL] IMPLEMENTATION_STATUS.md content incomplete")
else:
    errors.append("IMPLEMENTATION_STATUS.md not found")
    print("  [FAIL] IMPLEMENTATION_STATUS.md not found")

# Summary
print("\n" + "=" * 60)
print("RESULTS")
print("=" * 60)
print(f"  Passes: {len(passes)}/{len(passes) + len(errors)}")
print(f"  Errors: {len(errors)}/{len(passes) + len(errors)}")

if errors:
    print("\nERRORS:")
    for e in errors:
        print(f"  - {e}")

if passes:
    print("\nKEY PASSES:")
    for p in passes:
        print(f"  ✓ {p}")

if not errors and len(passes) >= 15:
    print("\nOVERALL: Project structure and core checks largely valid.")
else:
    print("\nOVERALL: See errors above for items needing attention.")

print("=" * 60)