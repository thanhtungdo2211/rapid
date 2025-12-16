#!/usr/bin/env python3
"""
Migration script to help move existing code to the new structure.

This script provides utilities to migrate from the old flat structure
to the new organized package structure.
"""

import shutil
from pathlib import Path
from typing import Dict, List


class CodeMigrator:
    """Helper class for migrating code to new structure."""

    # Map old files to new locations
    FILE_MAPPING: Dict[str, str] = {
        "base.py": "src/rapid/core/models/base.py",
        "model.py": "src/rapid/core/models/detector.py",
        "visual_concept.py": "src/rapid/core/concepts/visual_concept.py",
        "visual_concept_store.py": "src/rapid/core/concepts/visual_concept_store.py",
        "routes.py": "src/rapid/api/routes/legacy_routes.py",
        # Add more mappings as needed
    }

    # Import replacements
    IMPORT_REPLACEMENTS: Dict[str, str] = {
        "from base import": "from rapid.core.models.base import",
        "from model import": "from rapid.core.models.detector import",
        "from visual_concept import": "from rapid.core.concepts.visual_concept import",
        "from visual_concept_store import": "from rapid.core.concepts.visual_concept_store import",
    }

    def __init__(self, root_dir: Path):
        """
        Initialize migrator.

        Args:
            root_dir: Root directory of the project
        """
        self.root_dir = root_dir

    def backup_files(self, backup_dir: str = "backup_old_structure") -> None:
        """
        Create backup of original files.

        Args:
            backup_dir: Name of backup directory
        """
        backup_path = self.root_dir / backup_dir
        backup_path.mkdir(exist_ok=True)

        print(f"Creating backup in {backup_path}")

        for old_file in self.FILE_MAPPING.keys():
            old_path = self.root_dir / old_file
            if old_path.exists():
                backup_file = backup_path / old_file
                shutil.copy2(old_path, backup_file)
                print(f"  ✓ Backed up {old_file}")

    def update_imports(self, file_path: Path) -> None:
        """
        Update import statements in a file.

        Args:
            file_path: Path to file to update
        """
        if not file_path.exists():
            return

        content = file_path.read_text()
        modified = False

        for old_import, new_import in self.IMPORT_REPLACEMENTS.items():
            if old_import in content:
                content = content.replace(old_import, new_import)
                modified = True

        if modified:
            file_path.write_text(content)
            print(f"  ✓ Updated imports in {file_path.name}")

    def update_all_imports(self) -> None:
        """Update imports in all Python files in src/."""
        src_dir = self.root_dir / "src" / "rapid"

        if not src_dir.exists():
            print("Source directory not found. Run refactoring first.")
            return

        print("Updating imports in all Python files...")

        for py_file in src_dir.rglob("*.py"):
            self.update_imports(py_file)

    def check_old_files(self) -> List[str]:
        """
        Check which old files still exist in root.

        Returns:
            List of old files that still exist
        """
        existing = []
        for old_file in self.FILE_MAPPING.keys():
            if (self.root_dir / old_file).exists():
                existing.append(old_file)
        return existing

    def clean_old_files(self, backup_first: bool = True) -> None:
        """
        Remove old files from root directory.

        Args:
            backup_first: Whether to create backup before deleting
        """
        old_files = self.check_old_files()

        if not old_files:
            print("✓ No old files to clean")
            return

        if backup_first:
            print("Creating backup before cleaning...")
            self.backup_files("backup_before_clean")

        print(f"\nRemoving {len(old_files)} old files:")
        for old_file in old_files:
            old_path = self.root_dir / old_file
            if old_path.exists():
                old_path.unlink()
                print(f"  ✓ Removed {old_file}")

        print(f"\n✓ Cleaned {len(old_files)} old files")

    def report_status(self) -> None:
        """Print migration status report."""
        print("\n" + "=" * 60)
        print("MIGRATION STATUS REPORT")
        print("=" * 60)

        # Check new structure
        src_dir = self.root_dir / "src" / "rapid"
        if src_dir.exists():
            print("✓ New package structure created")
        else:
            print("✗ New package structure NOT found")

        # Check old files
        old_files = self.check_old_files()
        if old_files:
            print(f"\n⚠ {len(old_files)} old files still in root:")
            for f in old_files:
                print(f"  - {f}")
            print("\nConsider moving or removing these files.")
        else:
            print("✓ All old files migrated or removed")

        # Check tests
        tests_dir = self.root_dir / "tests"
        if tests_dir.exists() and list(tests_dir.glob("test_*.py")):
            print("✓ Test files created")
        else:
            print("⚠ No test files found")

        # Check config files
        config_files = [".gitignore", "requirements.txt", "setup.py", "pyproject.toml"]
        for cfg in config_files:
            if (self.root_dir / cfg).exists():
                print(f"✓ {cfg} created")
            else:
                print(f"✗ {cfg} missing")

        print("=" * 60)


def main():
    """Main migration workflow."""
    import sys

    # Get project root
    root = Path(__file__).parent.parent
    migrator = CodeMigrator(root)

    print("RAPID Code Migration Tool")
    print("=" * 60)

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "backup":
            migrator.backup_files()
            print("\n✓ Backup complete")

        elif command == "update-imports":
            migrator.update_all_imports()
            print("\n✓ Import updates complete")

        elif command == "status":
            migrator.report_status()

        elif command == "clean":
            print("\n⚠️  WARNING: This will delete old files from root directory!")
            print("A backup will be created first in 'backup_before_clean/'\n")
            response = input("Continue? (yes/no): ").strip().lower()
            if response == "yes":
                migrator.clean_old_files(backup_first=True)
            else:
                print("Cancelled.")

        elif command == "clean-no-backup":
            print("\n⚠️  WARNING: This will delete old files WITHOUT backup!")
            response = input("Are you sure? (yes/no): ").strip().lower()
            if response == "yes":
                migrator.clean_old_files(backup_first=False)
            else:
                print("Cancelled.")

        elif command == "help":
            print(__doc__)
            print("\nCommands:")
            print("  backup         - Create backup of old files")
            print("  update-imports - Update import statements")
            print("  status         - Show migration status")
            print("  clean          - Remove old files (with backup)")
            print("  clean-no-backup - Remove old files (without backup)")
            print("  help           - Show this help")

        else:
            print(f"Unknown command: {command}")
            print("Run 'python scripts/migrate.py help' for usage")

    else:
        # Interactive mode
        migrator.report_status()
        print("\nRun with a command:")
        print("  python scripts/migrate.py [backup|update-imports|status|help]")


if __name__ == "__main__":
    main()
