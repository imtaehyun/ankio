"""
Test for project directory structure and configuration files
TC-001: Project creation success
TC-002: Dependency installation verification
"""

import os
import json
import pytest
from pathlib import Path


class TestProjectStructure:
    """Test suite for project initialization and structure"""

    def setup_method(self):
        """Set up test environment"""
        self.root_dir = Path("/Users/taehyuim/project-private/ankio")

    def test_root_directory_structure(self):
        """TC-001: Verify that all required directories are created"""
        required_dirs = [
            "frontend",
            "backend",
            "docs",
            "scripts",
        ]

        for dir_name in required_dirs:
            dir_path = self.root_dir / dir_name
            assert dir_path.exists(), f"Directory {dir_name} does not exist"
            assert dir_path.is_dir(), f"{dir_name} is not a directory"

    def test_frontend_configuration_files(self):
        """TC-001: Verify frontend configuration files exist"""
        frontend_dir = self.root_dir / "frontend"
        required_files = [
            "package.json",
            "tsconfig.json",
            "next.config.js",
            ".eslintrc.json",
            "tailwind.config.js",
        ]

        for file_name in required_files:
            file_path = frontend_dir / file_name
            assert file_path.exists(), f"Frontend file {file_name} does not exist"

    def test_backend_configuration_files(self):
        """TC-001: Verify backend configuration files exist"""
        backend_dir = self.root_dir / "backend"
        required_files = [
            "pyproject.toml",
            "requirements.txt",
            "app/main.py",
        ]

        for file_name in required_files:
            file_path = backend_dir / file_name
            assert file_path.exists(), f"Backend file {file_name} does not exist"

    def test_environment_example_file(self):
        """TC-001: Verify .env.example file exists"""
        env_example = self.root_dir / ".env.example"
        assert env_example.exists(), ".env.example file does not exist"

        # Verify it contains necessary environment variables
        with open(env_example, "r") as f:
            content = f.read()
            required_vars = [
                "NEXT_PUBLIC_CONVEX_URL",
                "CONVEX_DEPLOYMENT",
                "FASTAPI_SECRET_KEY",
                "DATABASE_URL",
            ]
            for var in required_vars:
                assert var in content, f"Environment variable {var} not found in .env.example"

    def test_readme_documentation(self):
        """TC-001: Verify README.md exists and contains project information"""
        readme = self.root_dir / "README.md"
        assert readme.exists(), "README.md does not exist"

        with open(readme, "r") as f:
            content = f.read()
            assert "Ankio" in content, "README.md does not contain project name"
            assert "## Installation" in content, "README.md does not contain installation section"
            assert "## Development" in content, "README.md does not contain development section"

    def test_package_json_dependencies(self):
        """TC-002: Verify frontend package.json contains required dependencies"""
        package_json_path = self.root_dir / "frontend" / "package.json"

        if package_json_path.exists():
            with open(package_json_path, "r") as f:
                package_data = json.load(f)

            dependencies = package_data.get("dependencies", {})
            dev_dependencies = package_data.get("devDependencies", {})

            # Check for required dependencies
            required_deps = {
                "next": ">=16.0.0",
                "react": ">=19.0.0",
                "react-dom": ">=19.0.0",
                "convex": ">=1.0.0",
            }

            for dep, version in required_deps.items():
                assert dep in dependencies or dep in dev_dependencies, f"Dependency {dep} not found"

    def test_pyproject_toml_dependencies(self):
        """TC-002: Verify backend pyproject.toml contains required dependencies"""
        pyproject_path = self.root_dir / "backend" / "pyproject.toml"

        if pyproject_path.exists():
            import tomllib
            with open(pyproject_path, "rb") as f:
                pyproject_data = tomllib.load(f)

            dependencies = pyproject_data.get("project", {}).get("dependencies", [])

            # Check for required dependencies
            required_deps = [
                "fastapi>=0.118.0",
                "uvicorn[standard]",
                "pydantic>=2.9.0",
                "sqlalchemy>=2.0.0",
                "python-jose[cryptography]",
            ]

            for dep in required_deps:
                dep_name = dep.split(">=")[0].split("[")[0]
                assert any(dep_name in d for d in dependencies), f"Dependency {dep_name} not found"

    def test_scripts_directory(self):
        """TC-001: Verify scripts directory contains development scripts"""
        scripts_dir = self.root_dir / "scripts"
        required_scripts = [
            "dev.sh",
            "build.sh",
            "test.sh",
        ]

        for script_name in required_scripts:
            script_path = scripts_dir / script_name
            assert script_path.exists(), f"Script {script_name} does not exist"
            # Check if scripts are executable
            assert os.access(script_path, os.X_OK), f"Script {script_name} is not executable"