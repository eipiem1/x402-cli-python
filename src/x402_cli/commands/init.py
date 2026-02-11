"""
Initialize command - Creates a new x402-enabled API project
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import Dict
import click


TEMPLATES_DIR = Path(__file__).parent.parent / 'templates'


def init_command(name: str, chain: str, framework: str) -> None:
    """Initialize a new x402 project"""
    target_dir = Path.cwd() / name

    click.echo(click.style('Creating x402 project structure...', fg='blue'))

    try:
        if target_dir.exists():
            click.echo(click.style(f'Directory "{name}" already exists', fg='red'))
            raise SystemExit(1)

        target_dir.mkdir(parents=True)

        template_dir = TEMPLATES_DIR / framework

        if not template_dir.exists():
            click.echo(click.style(f'Template for framework "{framework}" not found', fg='red'))
            raise SystemExit(1)

        copy_template_files(template_dir, target_dir, {'name': name, 'chain': chain})

        # Initialize git repository
        click.echo(click.style('Initializing git repository...', fg='blue'))
        subprocess.run(['git', 'init'], cwd=target_dir, capture_output=True, check=True)
        click.echo(click.style('✓ Git repository initialized', fg='green'))

        # Create virtual environment
        click.echo(click.style('Creating virtual environment...', fg='blue'))
        venv_dir = target_dir / 'venv'
        subprocess.run([sys.executable, '-m', 'venv', str(venv_dir)], capture_output=True, check=True)
        click.echo(click.style('✓ Virtual environment created', fg='green'))

        click.echo(click.style('✓ Created project structure', fg='green'))
        click.echo(click.style('✓ Generated configuration', fg='green'))
        click.echo(click.style('\nNext steps:', fg='yellow'))
        click.echo(f'  cd {name}')
        
        # Determine activation command based on OS
        if os.name == 'nt':  # Windows
            click.echo('  venv\\Scripts\\activate')
        else:  # Unix/Linux/Mac
            click.echo('  source venv/bin/activate')
        
        click.echo('  pip install -r requirements.txt')
        click.echo('  cp .env.example .env')
        click.echo('  # Edit .env with your settings')
        click.echo('  x402 wallet create --network testnet')
    except Exception as error:
        click.echo(click.style(f'Error creating project: {error}', fg='red'))
        raise SystemExit(1)


def copy_template_files(source_dir: Path, target_dir: Path, vars: Dict[str, str]) -> None:
    """Copy template files with variable substitution"""
    for file_path in get_all_files(source_dir):
        relative_path = file_path.relative_to(source_dir)
        target_path = target_dir / relative_path

        target_path.parent.mkdir(parents=True, exist_ok=True)

        content = file_path.read_text(encoding='utf-8')
        for key, value in vars.items():
            content = content.replace(f'{{{{{key}}}}}', value)

        target_path.write_text(content, encoding='utf-8')


def get_all_files(directory: Path) -> list:
    """Get all files recursively in a directory"""
    files = []
    for entry in directory.iterdir():
        if entry.is_dir():
            files.extend(get_all_files(entry))
        else:
            files.append(entry)
    return files
