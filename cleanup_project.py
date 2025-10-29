#!/usr/bin/env python3
"""
Project Cleanup Script
Organizes root directory by moving files to appropriate folders

Usage:
    python cleanup_project.py [--dry-run]

Features:
    - Moves old scripts to scripts/ folder
    - Organizes documentation
    - Moves test files to tests/ folder
    - Creates clean root directory
    - Preserves important files
    - Dry-run mode for preview
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict
import argparse

# ANSI color codes
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_success(text: str):
    print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")

def print_warning(text: str):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.ENDC}")

def print_info(text: str):
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.ENDC}")

def print_error(text: str):
    print(f"{Colors.RED}❌ {text}{Colors.ENDC}")


class ProjectCleanup:
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.root = Path(".")
        self.moved_files = 0
        self.created_dirs = 0
        
        # Define file organization rules
        self.organization_rules = {
            "scripts/": [
                "add_course_purchase_tables.py",
                "add_indexes.py",
                "add_reset_token_fields.py",
                "add_user_columns.py",
                "check_bank_details.py",
                "create_admin.py",
                "create_admin_user.py",
                "create_bank_details_table.py",
                "create_studio_tables.py",
                "create_tables.py",
                "debug_referrals.py",
                "list_routes.py",
                "migrate_to_postgresql.py",
                "migrate_user_columns.sql",
                "populate_demo_courses.py",
                "reset_database.py",
                "seed_courses.py",
                "seed_packages.py",
                "test_api.py",
                "test_endpoints.py",
                "test_password_change.py",
                "test_security_features.py",
                "organize_docs.sh",
                "playwright_test_flow.py",
                "test_frontend.py",
                "TEST_IMAGE_GENERATION.sh",
            ],
            "scripts/powershell/": [
                "deploy.ps1",
                "restart.ps1",
                "start-backend.ps1",
                "start-frontend.ps1",
            ],
            "scripts/bash/": [
                "start_backend.sh",
            ],
            "docs/archive/": [
                "CHANGELOG.md",
                "FINAL_IMPLEMENTATION_SUMMARY.md",
                "QUICK_START.md",
                "START_HERE.md",
            ],
        }
        
        # Files to keep in root
        self.keep_in_root = {
            "README.md",
            "docker-compose.yml",
            "docker-compose.postgres.yml",
            ".gitignore",
            ".env",
            ".env.example",
            "migrate_to_postgres.py",
            "cleanup_project.py",
        }

    def create_directory(self, path: Path):
        """Create directory if it doesn't exist"""
        if not path.exists():
            if not self.dry_run:
                path.mkdir(parents=True, exist_ok=True)
            print_success(f"Created directory: {path}")
            self.created_dirs += 1
        else:
            print_info(f"Directory exists: {path}")

    def move_file(self, source: Path, destination: Path):
        """Move file to destination"""
        if not source.exists():
            print_warning(f"File not found: {source}")
            return
        
        # Create destination directory
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        if self.dry_run:
            print_info(f"Would move: {source} -> {destination}")
        else:
            try:
                shutil.move(str(source), str(destination))
                print_success(f"Moved: {source} -> {destination}")
                self.moved_files += 1
            except Exception as e:
                print_error(f"Failed to move {source}: {str(e)}")

    def organize_backend_scripts(self):
        """Move backend scripts to backend/scripts/"""
        print_info("\n📦 Organizing backend scripts...")
        
        backend_scripts = [
            "backend/add_course_purchase_tables.py",
            "backend/add_indexes.py",
            "backend/add_reset_token_fields.py",
            "backend/add_user_columns.py",
            "backend/check_bank_details.py",
            "backend/create_admin.py",
            "backend/create_admin_user.py",
            "backend/create_bank_details_table.py",
            "backend/create_studio_tables.py",
            "backend/create_tables.py",
            "backend/debug_referrals.py",
            "backend/list_routes.py",
            "backend/migrate_to_postgresql.py",
            "backend/migrate_user_columns.sql",
            "backend/populate_demo_courses.py",
            "backend/reset_database.py",
            "backend/seed_courses.py",
            "backend/seed_packages.py",
            "backend/test_api.py",
            "backend/test_endpoints.py",
            "backend/test_password_change.py",
            "backend/test_security_features.py",
        ]
        
        dest_dir = Path("backend/scripts/old")
        self.create_directory(dest_dir)
        
        for script in backend_scripts:
            source = Path(script)
            if source.exists():
                dest = dest_dir / source.name
                self.move_file(source, dest)

    def organize_root_files(self):
        """Organize root directory files"""
        print_info("\n📦 Organizing root directory...")
        
        for dest_folder, files in self.organization_rules.items():
            dest_path = self.root / dest_folder
            self.create_directory(dest_path)
            
            for filename in files:
                source = self.root / filename
                if source.exists() and filename not in self.keep_in_root:
                    dest = dest_path / filename
                    self.move_file(source, dest)

    def organize_docs(self):
        """Organize documentation files"""
        print_info("\n📚 Organizing documentation...")
        
        # Already organized in docs/ folder
        # Just ensure structure exists
        doc_folders = [
            "docs/api",
            "docs/deployment",
            "docs/features",
            "docs/guides",
            "docs/setup",
            "docs/testing",
            "docs/archive",
        ]
        
        for folder in doc_folders:
            self.create_directory(Path(folder))

    def clean_empty_dirs(self):
        """Remove empty directories"""
        print_info("\n🧹 Cleaning empty directories...")
        
        # Don't actually remove in dry-run
        if self.dry_run:
            print_info("Skipping empty directory cleanup in dry-run mode")
            return
        
        # Remove empty backend/backend if exists
        backend_backend = Path("backend/backend")
        if backend_backend.exists() and backend_backend.is_dir():
            try:
                if not any(backend_backend.iterdir()):
                    backend_backend.rmdir()
                    print_success("Removed empty directory: backend/backend")
            except Exception as e:
                print_warning(f"Could not remove backend/backend: {str(e)}")

    def create_clean_readme(self):
        """Create a clean README for root"""
        print_info("\n📝 Checking README...")
        
        readme_path = Path("README.md")
        if readme_path.exists():
            print_info("README.md already exists - keeping current version")
        else:
            print_warning("README.md not found - consider creating one")

    def generate_summary(self):
        """Generate cleanup summary"""
        print_info("\n" + "="*70)
        print_info("CLEANUP SUMMARY")
        print_info("="*70)
        
        if self.dry_run:
            print_warning("DRY RUN MODE - No files were actually moved")
        
        print_success(f"Directories created: {self.created_dirs}")
        print_success(f"Files moved: {self.moved_files}")
        
        print_info("\n📁 Recommended root directory structure:")
        print_info("  ├── README.md")
        print_info("  ├── docker-compose.postgres.yml")
        print_info("  ├── migrate_to_postgres.py")
        print_info("  ├── backend/")
        print_info("  ├── frontend/")
        print_info("  ├── docs/")
        print_info("  ├── scripts/")
        print_info("  └── tests/")

    def run(self):
        """Run the cleanup process"""
        print_info(f"\n{'='*70}")
        print_info(f"PROJECT CLEANUP TOOL")
        print_info(f"{'='*70}\n")
        
        if self.dry_run:
            print_warning("Running in DRY-RUN mode - no files will be moved\n")
        
        # Run cleanup steps
        self.organize_backend_scripts()
        self.organize_root_files()
        self.organize_docs()
        self.clean_empty_dirs()
        self.create_clean_readme()
        
        # Show summary
        self.generate_summary()
        
        if self.dry_run:
            print_info("\n💡 Run without --dry-run to actually move files")


def main():
    parser = argparse.ArgumentParser(description="Clean up project directory structure")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without actually moving files"
    )
    
    args = parser.parse_args()
    
    cleanup = ProjectCleanup(dry_run=args.dry_run)
    cleanup.run()


if __name__ == "__main__":
    main()

