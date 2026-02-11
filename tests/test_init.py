"""
Tests for init command
"""
import json
import os
import shutil
from pathlib import Path
from unittest.mock import Mock, patch
import pytest

from x402_cli.commands.init import init_command, copy_template_files


class TestInitCommand:
    """Test init command functionality"""
    
    def test_copy_template_files_with_substitution(self, temp_dir):
        """Test template file copying with variable substitution"""
        # Create source template structure
        source = temp_dir / 'templates' / 'flask'
        source.mkdir(parents=True)
        
        # Create a template file with placeholders
        template_file = source / 'config.py'
        template_file.write_text('PROJECT_NAME = "{{name}}"\nCHAIN = "{{chain}}"')
        
        # Copy to target
        target = temp_dir / 'output'
        copy_template_files(source, target, {'name': 'my-project', 'chain': 'aptos'})
        
        # Verify substitution worked
        result_file = target / 'config.py'
        assert result_file.exists()
        content = result_file.read_text()
        assert 'my-project' in content
        assert 'aptos' in content
    
    @patch('x402_cli.commands.init.subprocess.run')
    @patch('x402_cli.commands.init.sys')
    def test_init_command_creates_project_structure(self, mock_sys, mock_run, temp_dir):
        """Test that init_command creates proper project structure"""
        mock_sys.executable = 'python'
        mock_run.return_value = Mock(returncode=0)
        
        original_cwd = os.getcwd()
        project_dir = None
        try:
            os.chdir(temp_dir)
            project_name = 'test-api'
            project_dir = temp_dir / project_name
            init_command(project_name, 'aptos', 'flask')
            
            assert project_dir.exists()
            assert (project_dir / 'server.py').exists()
            assert (project_dir / 'requirements.txt').exists()
        finally:
            os.chdir(original_cwd)
            # Clean up created directory
            if project_dir and project_dir.exists():
                shutil.rmtree(project_dir, ignore_errors=True)
    
    def test_init_command_fails_on_existing_directory(self, temp_dir):
        """Test that init_command fails if directory exists"""
        original_cwd = os.getcwd()
        existing_dir = None
        try:
            os.chdir(temp_dir)
            existing_dir = temp_dir / 'existing'
            existing_dir.mkdir()
            
            with pytest.raises(SystemExit) as exc_info:
                init_command('existing', 'aptos', 'flask')
            
            assert exc_info.value.code == 1
        finally:
            os.chdir(original_cwd)
            # Clean up created directory
            if existing_dir and existing_dir.exists():
                shutil.rmtree(existing_dir, ignore_errors=True)
