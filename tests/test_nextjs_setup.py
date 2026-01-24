"""
Test for Next.js frontend setup
TC-003: Development server validation
"""

import json
import os
from pathlib import Path
import pytest


class TestNextJsSetup:
    """Test suite for Next.js frontend configuration"""

    def setup_method(self):
        """Set up test environment"""
        self.frontend_dir = Path("/Users/taehyuim/project-private/ankio/frontend")

    def test_nextjs_package_json(self):
        """TC-002: Verify Next.js package.json is properly configured"""
        package_json = self.frontend_dir / "package.json"
        assert package_json.exists(), "package.json does not exist"

        with open(package_json, "r") as f:
            data = json.load(f)

        # Check basic fields
        assert "name" in data, "package.json missing name field"
        assert "version" in data, "package.json missing version field"
        assert "scripts" in data, "package.json missing scripts field"

        # Check scripts
        scripts = data["scripts"]
        required_scripts = ["dev", "build", "start", "lint"]
        for script in required_scripts:
            assert script in scripts, f"Missing script: {script}"

        # Check dependencies
        deps = data.get("dependencies", {})
        assert "next" in deps, "Next.js not in dependencies"
        assert "react" in deps, "React not in dependencies"
        assert "react-dom" in deps, "React DOM not in dependencies"

        # Verify Next.js version is 16+
        next_version = deps.get("next", "")
        assert next_version.startswith("^16") or next_version.startswith("16"), \
            f"Next.js version should be 16+, got {next_version}"

    def test_typescript_configuration(self):
        """TC-002: Verify TypeScript is properly configured"""
        tsconfig = self.frontend_dir / "tsconfig.json"
        assert tsconfig.exists(), "tsconfig.json does not exist"

        with open(tsconfig, "r") as f:
            data = json.load(f)

        # Check compiler options
        compiler_options = data.get("compilerOptions", {})
        assert compiler_options.get("strict") is True, "TypeScript strict mode not enabled"
        assert "jsx" in compiler_options, "JSX configuration missing"
        assert compiler_options.get("target"), "TypeScript target missing"
        assert compiler_options.get("module"), "TypeScript module missing"

    def test_tailwind_configuration(self):
        """TC-002: Verify Tailwind CSS is configured"""
        tailwind_config = self.frontend_dir / "tailwind.config.js"
        postcss_config = self.frontend_dir / "postcss.config.js"

        assert tailwind_config.exists() or (self.frontend_dir / "tailwind.config.ts").exists(), \
            "tailwind.config.js/ts does not exist"
        assert postcss_config.exists() or (self.frontend_dir / "postcss.config.mjs").exists(), \
            "postcss.config.js/mjs does not exist"

    def test_eslint_configuration(self):
        """TC-002: Verify ESLint is configured"""
        eslint_files = [
            ".eslintrc.json",
            ".eslintrc.js",
            "eslint.config.js",
            "eslint.config.mjs"
        ]

        eslint_exists = any((self.frontend_dir / file).exists() for file in eslint_files)
        assert eslint_exists, "No ESLint configuration file found"

    def test_next_config(self):
        """TC-002: Verify Next.js configuration file exists"""
        next_config_files = [
            "next.config.js",
            "next.config.mjs",
            "next.config.ts"
        ]

        config_exists = any((self.frontend_dir / file).exists() for file in next_config_files)
        assert config_exists, "No Next.js configuration file found"

    def test_app_directory_structure(self):
        """TC-002: Verify App Router directory structure"""
        app_dir = self.frontend_dir / "app"
        assert app_dir.exists(), "app directory does not exist"

        # Check for essential App Router files
        required_files = [
            "layout.tsx",
            "page.tsx",
        ]

        for file_name in required_files:
            file_path = app_dir / file_name
            assert file_path.exists(), f"App Router file {file_name} does not exist"

    def test_public_directory(self):
        """TC-002: Verify public directory exists"""
        public_dir = self.frontend_dir / "public"
        assert public_dir.exists(), "public directory does not exist"

    def test_gitignore(self):
        """TC-002: Verify .gitignore is configured for Next.js"""
        gitignore = self.frontend_dir / ".gitignore"
        assert gitignore.exists(), ".gitignore does not exist"

        with open(gitignore, "r") as f:
            content = f.read()

        required_ignores = [
            "node_modules",
            ".next",
            "out",
            ".env"  # Check for .env pattern which covers .env.local
        ]

        for ignore in required_ignores:
            assert ignore in content, f".gitignore missing {ignore}"