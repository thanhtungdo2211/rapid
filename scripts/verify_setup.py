#!/usr/bin/env python3
"""
Verification script to check refactored project setup.

Run this after refactoring to verify everything is in place.
"""

import sys
from pathlib import Path
from typing import List, Tuple


class ProjectVerifier:
    """Verify the refactored project structure."""

    def __init__(self, root_dir: Path):
        """Initialize verifier with project root."""
        self.root_dir = root_dir
        self.checks_passed = 0
        self.checks_failed = 0

    def check(self, condition: bool, success_msg: str, fail_msg: str) -> bool:
        """
        Check a condition and print result.

        Args:
            condition: Condition to check
            success_msg: Message if condition is True
            fail_msg: Message if condition is False

        Returns:
            The condition value
        """
        if condition:
            print(f"✓ {success_msg}")
            self.checks_passed += 1
        else:
            print(f"✗ {fail_msg}")
            self.checks_failed += 1
        return condition

    def check_file(self, path: str, description: str) -> bool:
        """Check if a file exists."""
        exists = (self.root_dir / path).exists()
        return self.check(
            exists,
            f"{description} exists",
            f"{description} missing: {path}"
        )

    def check_directory(self, path: str, description: str) -> bool:
        """Check if a directory exists."""
        exists = (self.root_dir / path).is_dir()
        return self.check(
            exists,
            f"{description} exists",
            f"{description} missing: {path}"
        )

    def verify_structure(self) -> None:
        """Verify directory structure."""
        print("\n" + "=" * 60)
        print("CHECKING PROJECT STRUCTURE")
        print("=" * 60 + "\n")

        # Root directories
        self.check_directory("src/rapid", "Main package")
        self.check_directory("tests", "Test directory")
        self.check_directory("docs", "Documentation directory")
        self.check_directory("scripts", "Scripts directory")

        # Core structure
        self.check_directory("src/rapid/core", "Core module")
        self.check_directory("src/rapid/core/models", "Models module")
        self.check_directory("src/rapid/core/concepts", "Concepts module")
        self.check_directory("src/rapid/api", "API module")
        self.check_directory("src/rapid/config", "Config module")
        self.check_directory("src/rapid/utils", "Utils module")

    def verify_config_files(self) -> None:
        """Verify configuration files."""
        print("\n" + "=" * 60)
        print("CHECKING CONFIGURATION FILES")
        print("=" * 60 + "\n")

        self.check_file("requirements.txt", "Requirements file")
        self.check_file("setup.py", "Setup script")
        self.check_file("pyproject.toml", "PyProject config")
        self.check_file(".gitignore", "Git ignore file")
        self.check_file(".env.example", "Environment template")
        self.check_file("Makefile", "Makefile")
        self.check_file("LICENSE", "License file")
        self.check_file(".pre-commit-config.yaml", "Pre-commit config")

    def verify_documentation(self) -> None:
        """Verify documentation files."""
        print("\n" + "=" * 60)
        print("CHECKING DOCUMENTATION")
        print("=" * 60 + "\n")

        self.check_file("README.md", "README")
        self.check_file("REFACTORING_SUMMARY.md", "Refactoring summary")
        self.check_file("QUICK_REFERENCE.py", "Quick reference")
        self.check_file("docs/REFACTORING_GUIDE.md", "Refactoring guide")

    def verify_core_files(self) -> None:
        """Verify core Python files."""
        print("\n" + "=" * 60)
        print("CHECKING CORE PYTHON FILES")
        print("=" * 60 + "\n")

        # Main package
        self.check_file("src/rapid/__init__.py", "Main __init__")

        # Core models
        self.check_file("src/rapid/core/models/base.py", "BaseDetector")
        self.check_file("src/rapid/core/models/__init__.py", "Models __init__")

        # Concepts
        self.check_file("src/rapid/core/concepts/visual_concept.py", "VisualConcept")
        self.check_file("src/rapid/core/concepts/visual_concept_store.py", "ConceptStore")
        self.check_file("src/rapid/core/concepts/similarity.py", "Similarity utils")

        # Config
        self.check_file("src/rapid/config/settings.py", "Settings")
        self.check_file("src/rapid/config/logging_config.py", "Logging config")

        # Utils
        self.check_file("src/rapid/utils/tensor_utils.py", "Tensor utils")
        self.check_file("src/rapid/utils/image_utils.py", "Image utils")

        # API
        self.check_file("src/rapid/api/main.py", "API main")
        self.check_file("src/rapid/api/routes/health.py", "Health route")
        self.check_file("src/rapid/api/routes/detection.py", "Detection route")
        self.check_file("src/rapid/api/routes/concepts.py", "Concepts route")

    def verify_tests(self) -> None:
        """Verify test files."""
        print("\n" + "=" * 60)
        print("CHECKING TEST FILES")
        print("=" * 60 + "\n")

        self.check_file("tests/__init__.py", "Tests __init__")
        self.check_file("tests/test_visual_concept.py", "VisualConcept tests")
        self.check_file("tests/test_visual_concept_store.py", "ConceptStore tests")

    def check_imports(self) -> None:
        """Check if key modules can be imported."""
        print("\n" + "=" * 60)
        print("CHECKING PYTHON IMPORTS")
        print("=" * 60 + "\n")

        import_tests = [
            ("rapid", "Main package"),
            ("rapid.core.models.base", "BaseDetector"),
            ("rapid.core.concepts.visual_concept", "VisualConcept"),
            ("rapid.core.concepts.visual_concept_store", "VisualConceptStore"),
            ("rapid.config.settings", "Settings"),
            ("rapid.config.logging_config", "Logging"),
        ]

        for module_name, description in import_tests:
            try:
                __import__(module_name)
                self.check(True, f"Can import {description}", "")
            except ImportError as e:
                self.check(False, "", f"Cannot import {description}: {e}")

    def print_summary(self) -> None:
        """Print verification summary."""
        print("\n" + "=" * 60)
        print("VERIFICATION SUMMARY")
        print("=" * 60)

        total = self.checks_passed + self.checks_failed
        success_rate = (self.checks_passed / total * 100) if total > 0 else 0

        print(f"\n✓ Passed: {self.checks_passed}")
        print(f"✗ Failed: {self.checks_failed}")
        print(f"Success Rate: {success_rate:.1f}%")

        if self.checks_failed == 0:
            print("\n🎉 All checks passed! Project is properly set up.")
            print("\nNext steps:")
            print("  1. Install: pip install -e '.[dev]'")
            print("  2. Configure: cp .env.example .env && edit .env")
            print("  3. Test: pytest")
            print("  4. Run: make run-dev")
        else:
            print("\n⚠️  Some checks failed. Please review and fix issues above.")

        print("=" * 60 + "\n")

    def run_all_checks(self) -> int:
        """Run all verification checks."""
        print("\n" + "=" * 60)
        print("RAPID PROJECT VERIFICATION")
        print("=" * 60)

        self.verify_structure()
        self.verify_config_files()
        self.verify_documentation()
        self.verify_core_files()
        self.verify_tests()

        # Try importing (may fail if not installed)
        print("\nNote: Import checks require package installation")
        print("Run 'pip install -e .' first if you see import errors\n")

        self.print_summary()

        return 0 if self.checks_failed == 0 else 1


def main():
    """Main entry point."""
    root = Path(__file__).parent.parent
    verifier = ProjectVerifier(root)
    sys.exit(verifier.run_all_checks())


if __name__ == "__main__":
    main()
