"""
Test for shadcn/ui component integration
TC-002: UI component library setup
"""

import json
import os
from pathlib import Path
import pytest


class TestShadcnUI:
    """Test suite for shadcn/ui component integration"""

    def setup_method(self):
        """Set up test environment"""
        self.frontend_dir = Path("/Users/taehyuim/project-private/ankio/frontend")

    def test_shadcn_components_json(self):
        """Verify components.json exists for shadcn/ui configuration"""
        components_json = self.frontend_dir / "components.json"
        assert components_json.exists(), "components.json does not exist"

        with open(components_json, "r") as f:
            data = json.load(f)

        # Check essential configuration
        assert "style" in data, "components.json missing style field"
        assert "tailwind" in data, "components.json missing tailwind config"
        assert "aliases" in data, "components.json missing aliases config"

    def test_ui_components_directory(self):
        """Verify UI components directory structure"""
        components_dir = self.frontend_dir / "components"
        ui_dir = components_dir / "ui"

        assert components_dir.exists(), "components directory does not exist"
        assert ui_dir.exists(), "components/ui directory does not exist"

    def test_essential_ui_components(self):
        """Verify essential shadcn/ui components are installed"""
        ui_dir = self.frontend_dir / "components" / "ui"

        # Check for at least some basic components
        essential_components = [
            "button.tsx",
            "card.tsx",
            "input.tsx",
        ]

        installed_components = list(ui_dir.glob("*.tsx")) if ui_dir.exists() else []
        assert len(installed_components) > 0, "No shadcn/ui components installed"

        # Check for at least one essential component
        component_names = [c.name for c in installed_components]
        has_essential = any(comp in component_names for comp in essential_components)
        assert has_essential, f"No essential components found. Expected at least one of {essential_components}"

    def test_utils_file(self):
        """Verify utils file for cn() helper exists"""
        utils_file = self.frontend_dir / "lib" / "utils.ts"
        assert utils_file.exists(), "lib/utils.ts does not exist"

        with open(utils_file, "r") as f:
            content = f.read()

        # Check for cn function
        assert "cn(" in content or "cn =" in content, "cn() helper function not found in utils.ts"
        assert "clsx" in content, "clsx import not found in utils.ts"

    def test_tailwind_config_extended(self):
        """Verify Tailwind config is extended for shadcn/ui"""
        tailwind_config = None

        # Check for either .js or .ts config
        for ext in [".ts", ".js"]:
            config_path = self.frontend_dir / f"tailwind.config{ext}"
            if config_path.exists():
                tailwind_config = config_path
                break

        assert tailwind_config is not None, "No tailwind.config file found"

        with open(tailwind_config, "r") as f:
            content = f.read()

        # Check for shadcn/ui specific configurations
        assert "content:" in content, "Tailwind content configuration missing"
        assert "./components/**/*.{js,ts,jsx,tsx" in content or "./components/**/*.{ts,tsx}" in content, \
            "Components directory not in Tailwind content"

    def test_package_json_has_ui_dependencies(self):
        """Verify package.json has required UI dependencies"""
        package_json = self.frontend_dir / "package.json"

        with open(package_json, "r") as f:
            data = json.load(f)

        all_deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}

        # Check for required dependencies for shadcn/ui
        required_deps = [
            "clsx",
            "tailwind-merge",
            "class-variance-authority",
        ]

        for dep in required_deps:
            assert dep in all_deps, f"Required dependency {dep} not found in package.json"

    def test_globals_css_configured(self):
        """Verify global CSS is configured for shadcn/ui"""
        globals_css = self.frontend_dir / "app" / "globals.css"
        assert globals_css.exists(), "app/globals.css does not exist"

        with open(globals_css, "r") as f:
            content = f.read()

        # Check for Tailwind directives (v3) or import (v4)
        has_v3_directives = (
            "@tailwind base" in content and
            "@tailwind components" in content and
            "@tailwind utilities" in content
        )
        has_v4_import = '@import "tailwindcss"' in content

        assert has_v3_directives or has_v4_import, "Tailwind CSS not properly configured"

        # Check for CSS variables (theme) or layer configuration
        assert ":root" in content or "@layer base" in content or "@theme" in content, \
            "CSS variables/theme configuration missing"