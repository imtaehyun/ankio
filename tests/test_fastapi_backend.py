"""
Test for FastAPI backend structure
TC-004: Backend API server setup
TC-005: API endpoint implementation
"""

import os
import tomllib
from pathlib import Path
import pytest


class TestFastAPIBackend:
    """Test suite for FastAPI backend configuration"""

    def setup_method(self):
        """Set up test environment"""
        self.backend_dir = Path("/Users/taehyuim/project-private/ankio/backend")

    def test_backend_directory_structure(self):
        """TC-004: Verify backend directory structure"""
        required_dirs = [
            "app",
            "app/api",
            "app/core",
            "app/models",
            "app/schemas",
            "app/services",
            "tests",
        ]

        for dir_name in required_dirs:
            dir_path = self.backend_dir / dir_name
            assert dir_path.exists(), f"Backend directory {dir_name} does not exist"
            assert dir_path.is_dir(), f"{dir_name} is not a directory"

    def test_main_app_file(self):
        """TC-004: Verify main FastAPI app file exists"""
        main_file = self.backend_dir / "app" / "main.py"
        assert main_file.exists(), "app/main.py does not exist"

        with open(main_file, "r") as f:
            content = f.read()

        # Check for FastAPI imports and app creation
        assert "from fastapi import FastAPI" in content, "FastAPI import missing"
        assert "app = FastAPI" in content or "FastAPI(" in content, "FastAPI app not initialized"

        # Check for CORS middleware
        assert "CORSMiddleware" in content, "CORS middleware not configured"

        # Check for health endpoint
        assert '"/health"' in content or "'/health'" in content, "Health endpoint not found"

    def test_pyproject_toml_configuration(self):
        """TC-004: Verify pyproject.toml exists and is configured"""
        pyproject_file = self.backend_dir / "pyproject.toml"
        assert pyproject_file.exists(), "pyproject.toml does not exist"

        with open(pyproject_file, "rb") as f:
            data = tomllib.load(f)

        # Check project metadata
        project = data.get("project", {})
        assert "name" in project, "Project name not specified"
        assert "dependencies" in project, "Dependencies not specified"

        # Check for required dependencies
        dependencies = project.get("dependencies", [])
        required_deps = ["fastapi", "uvicorn", "pydantic", "sqlalchemy", "python-jose"]

        for dep in required_deps:
            assert any(dep in d for d in dependencies), f"Required dependency {dep} not found"

    def test_requirements_file(self):
        """TC-004: Verify requirements.txt exists"""
        requirements_file = self.backend_dir / "requirements.txt"
        assert requirements_file.exists(), "requirements.txt does not exist"

        with open(requirements_file, "r") as f:
            content = f.read()

        # Check for essential packages
        required_packages = [
            "fastapi",
            "uvicorn",
            "pydantic",
            "sqlalchemy",
        ]

        for package in required_packages:
            assert package in content.lower(), f"Package {package} not in requirements.txt"

    def test_api_router_structure(self):
        """TC-005: Verify API router structure"""
        api_dir = self.backend_dir / "app" / "api"

        # Check for __init__.py
        init_file = api_dir / "__init__.py"
        assert init_file.exists(), "app/api/__init__.py does not exist"

        # Check for at least one router file
        router_files = list(api_dir.glob("*.py"))
        assert len(router_files) >= 2, "No router files found in app/api/"  # At least __init__.py and one router

    def test_core_config(self):
        """TC-004: Verify core configuration module"""
        config_file = self.backend_dir / "app" / "core" / "config.py"
        assert config_file.exists(), "app/core/config.py does not exist"

        with open(config_file, "r") as f:
            content = f.read()

        # Check for Settings class
        assert "class Settings" in content, "Settings class not found"
        assert "BaseSettings" in content or "BaseModel" in content, "Settings not inheriting from Pydantic"

    def test_cors_configuration(self):
        """TC-004: Verify CORS is properly configured"""
        main_file = self.backend_dir / "app" / "main.py"

        with open(main_file, "r") as f:
            content = f.read()

        # Check CORS configuration
        assert "allow_origins" in content, "CORS allow_origins not configured"
        assert "allow_methods" in content, "CORS allow_methods not configured"
        assert "allow_headers" in content, "CORS allow_headers not configured"

    def test_health_endpoint(self):
        """TC-005: Verify health endpoint exists"""
        main_file = self.backend_dir / "app" / "main.py"

        with open(main_file, "r") as f:
            content = f.read()

        # Check for health endpoint implementation
        assert "@app.get" in content or "@router.get" in content, "No GET endpoints found"
        assert "/health" in content, "Health endpoint path not found"
        assert "status" in content.lower() or "healthy" in content.lower(), \
            "Health endpoint doesn't return status"

    def test_python_version(self):
        """TC-002: Verify Python version requirement"""
        pyproject_file = self.backend_dir / "pyproject.toml"

        with open(pyproject_file, "rb") as f:
            data = tomllib.load(f)

        # Check Python version
        project = data.get("project", {})
        requires_python = project.get("requires-python", "")

        assert requires_python, "Python version requirement not specified"
        assert "3.13" in requires_python or "3.12" in requires_python, \
            f"Python version should be 3.12+, got {requires_python}"

    def test_test_directory(self):
        """TC-004: Verify test directory structure"""
        tests_dir = self.backend_dir / "tests"
        assert tests_dir.exists(), "tests directory does not exist"

        # Check for __init__.py
        init_file = tests_dir / "__init__.py"
        assert init_file.exists(), "tests/__init__.py does not exist"

        # Check for at least one test file
        test_files = list(tests_dir.glob("test_*.py"))
        assert len(test_files) >= 1, "No test files found in tests/"