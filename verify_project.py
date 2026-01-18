#!/usr/bin/env python3
"""
Project Verification Script
Checks that all project components are in place and properly configured
"""

import os
import sys
from pathlib import Path

class ProjectVerifier:
    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.errors = []
        self.warnings = []
        self.success = []
    
    def verify_directory_structure(self):
        """Verify all required directories exist"""
        required_dirs = [
            'backend',
            'backend/config',
            'backend/tasks',
            'frontend',
            'frontend/src',
            'frontend/src/pages',
            'frontend/src/components',
            'frontend/public',
        ]
        
        for dir_path in required_dirs:
            full_path = self.project_root / dir_path
            if full_path.exists() and full_path.is_dir():
                self.success.append(f"✓ Directory exists: {dir_path}")
            else:
                self.errors.append(f"✗ Missing directory: {dir_path}")
    
    def verify_backend_files(self):
        """Verify all backend files exist"""
        backend_files = {
            'backend/manage.py': 'Django management script',
            'backend/requirements.txt': 'Python dependencies',
            'backend/.env.example': 'Environment template',
            'backend/config/settings.py': 'Django settings',
            'backend/config/urls.py': 'URL configuration',
            'backend/config/wsgi.py': 'WSGI application',
            'backend/tasks/models.py': 'Task model',
            'backend/tasks/views.py': 'API endpoints',
            'backend/tasks/serializers.py': 'Serializers',
            'backend/tasks/state_machine.py': 'State machine (CORE)',
            'backend/tasks/intent_parser.py': 'AI parser',
            'backend/tasks/ai_service.py': 'AI service',
            'backend/tasks/admin.py': 'Admin config',
            'backend/tasks/apps.py': 'App config',
            'backend/tasks/tests.py': 'Unit tests',
        }
        
        for file_path, description in backend_files.items():
            full_path = self.project_root / file_path
            if full_path.exists() and full_path.is_file():
                size = full_path.stat().st_size
                self.success.append(f"✓ {file_path} ({size} bytes)")
            else:
                self.errors.append(f"✗ Missing: {file_path} - {description}")
    
    def verify_frontend_files(self):
        """Verify all frontend files exist"""
        frontend_files = {
            'frontend/package.json': 'NPM configuration',
            'frontend/public/index.html': 'HTML entry point',
            'frontend/src/App.js': 'Root component',
            'frontend/src/api.js': 'API client',
            'frontend/src/index.js': 'React entry',
            'frontend/src/pages/LoginPage.js': 'Login page',
            'frontend/src/pages/TaskPage.js': 'Main task page',
            'frontend/src/components/TaskForm.js': 'Task form',
            'frontend/src/components/TaskList.js': 'Task list',
            'frontend/src/components/TaskItem.js': 'Task item',
            'frontend/src/components/AIAssistant.js': 'AI assistant',
        }
        
        for file_path, description in frontend_files.items():
            full_path = self.project_root / file_path
            if full_path.exists() and full_path.is_file():
                size = full_path.stat().st_size
                self.success.append(f"✓ {file_path} ({size} bytes)")
            else:
                self.errors.append(f"✗ Missing: {file_path} - {description}")
    
    def verify_documentation(self):
        """Verify all documentation files exist"""
        docs = [
            'README.md',
            'QUICK_START.md',
            'ARCHITECTURE.md',
            'API.md',
            'VIDEO_SUBMISSION_GUIDE.md',
            'PROJECT_SUMMARY.md',
        ]
        
        for doc in docs:
            doc_path = self.project_root / doc
            if doc_path.exists() and doc_path.is_file():
                size = doc_path.stat().st_size
                self.success.append(f"✓ Documentation: {doc} ({size} bytes)")
            else:
                self.errors.append(f"✗ Missing documentation: {doc}")
    
    def verify_dependencies(self):
        """Check that requirements are specified"""
        req_path = self.project_root / 'backend' / 'requirements.txt'
        pkg_path = self.project_root / 'frontend' / 'package.json'
        
        if req_path.exists():
            with open(req_path) as f:
                lines = f.readlines()
                pkg_count = len([l for l in lines if l.strip() and not l.startswith('#')])
                self.success.append(f"✓ requirements.txt has {pkg_count} packages")
        else:
            self.errors.append("✗ Missing requirements.txt")
        
        if pkg_path.exists():
            self.success.append("✓ package.json exists")
        else:
            self.errors.append("✗ Missing package.json")
    
    def verify_setup_scripts(self):
        """Check setup scripts exist"""
        scripts = ['setup.bat', 'setup.sh']
        for script in scripts:
            script_path = self.project_root / script
            if script_path.exists():
                self.success.append(f"✓ Setup script: {script}")
            else:
                self.warnings.append(f"⚠ Optional setup script missing: {script}")
    
    def verify_gitignore(self):
        """Check .gitignore files exist"""
        gitignore_files = [
            'backend/.gitignore',
            'frontend/.gitignore',
        ]
        
        for gitignore in gitignore_files:
            path = self.project_root / gitignore
            if path.exists():
                self.success.append(f"✓ {gitignore} found")
            else:
                self.warnings.append(f"⚠ Missing: {gitignore}")
    
    def verify_core_logic(self):
        """Verify core business logic files have content"""
        core_files = {
            'backend/tasks/state_machine.py': ['TaskStateMachine', 'VALID_TRANSITIONS'],
            'backend/tasks/intent_parser.py': ['AIIntentParser', 'IntentAction'],
            'backend/tasks/ai_service.py': ['AICommandProcessor'],
        }
        
        for file_path, required_strings in core_files.items():
            full_path = self.project_root / file_path
            try:
                with open(full_path, 'r') as f:
                    content = f.read()
                    missing = [s for s in required_strings if s not in content]
                    if not missing:
                        self.success.append(f"✓ {file_path} has required components")
                    else:
                        self.errors.append(f"✗ {file_path} missing: {', '.join(missing)}")
            except Exception as e:
                self.errors.append(f"✗ Error reading {file_path}: {e}")
    
    def run_all_checks(self):
        """Run all verification checks"""
        print("\n" + "="*70)
        print("PROJECT VERIFICATION REPORT")
        print("="*70 + "\n")
        
        print("📁 Checking directory structure...")
        self.verify_directory_structure()
        
        print("📄 Checking backend files...")
        self.verify_backend_files()
        
        print("🎨 Checking frontend files...")
        self.verify_frontend_files()
        
        print("📚 Checking documentation...")
        self.verify_documentation()
        
        print("📦 Checking dependencies...")
        self.verify_dependencies()
        
        print("🔧 Checking setup scripts...")
        self.verify_setup_scripts()
        
        print("🔒 Checking git configuration...")
        self.verify_gitignore()
        
        print("⭐ Checking core business logic...")
        self.verify_core_logic()
        
        self.print_results()
    
    def print_results(self):
        """Print verification results"""
        print("\n" + "="*70)
        print("VERIFICATION RESULTS")
        print("="*70 + "\n")
        
        if self.success:
            print(f"✅ SUCCESS ({len(self.success)} checks passed):\n")
            for msg in self.success[:10]:  # Show first 10
                print(f"  {msg}")
            if len(self.success) > 10:
                print(f"  ... and {len(self.success) - 10} more\n")
        
        if self.warnings:
            print(f"⚠️  WARNINGS ({len(self.warnings)} items):\n")
            for msg in self.warnings:
                print(f"  {msg}\n")
        
        if self.errors:
            print(f"❌ ERRORS ({len(self.errors)} issues):\n")
            for msg in self.errors:
                print(f"  {msg}\n")
            return False
        
        print("\n" + "="*70)
        print("✅ PROJECT STRUCTURE VERIFIED - READY FOR DEPLOYMENT")
        print("="*70 + "\n")
        return True


def main():
    project_root = Path.cwd()
    verifier = ProjectVerifier(project_root)
    
    success = verifier.run_all_checks()
    
    if success:
        print("Next steps:")
        print("  1. Run: setup.bat (or setup.sh on Mac/Linux)")
        print("  2. Or follow: QUICK_START.md")
        print("  3. Navigate to: http://localhost:3000")
        print("\nSee README.md for complete documentation.")
        return 0
    else:
        print("⚠️  Some issues found. Please check the errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
