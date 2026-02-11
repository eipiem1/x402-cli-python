"""
Tests for x402 CLI
"""
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import pytest
from click.testing import CliRunner

from x402_cli.cli import cli


@pytest.fixture
def runner():
    """CLI test runner"""
    return CliRunner()


class TestCLI:
    """Test main CLI functionality"""
    
    def test_cli_version(self, runner):
        """Test CLI version output"""
        result = runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert 'x402' in result.output
        assert '1.0.0' in result.output
    
    def test_cli_help(self, runner):
        """Test CLI help output"""
        result = runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert 'Developer CLI for x402' in result.output
        assert 'init' in result.output
        assert 'wallet' in result.output
        assert 'facilitator' in result.output
        assert 'test' in result.output
        assert 'deploy' in result.output


class TestInitCommand:
    """Test init command"""
    
    @patch('x402_cli.commands.init.subprocess.run')
    @patch('x402_cli.commands.init.sys')
    def test_init_creates_project(self, mock_sys, mock_run, runner):
        """Test that init creates a new project"""
        mock_sys.executable = 'python'
        mock_run.return_value = Mock(returncode=0)
        
        with runner.isolated_filesystem():
            result = runner.invoke(cli, ['init', 'test-project', '--chain', 'aptos', '--framework', 'flask'])
            
            assert result.exit_code == 0
            assert 'Creating x402 project' in result.output
            assert Path('test-project').exists()
            assert Path('test-project/server.py').exists()
    
    def test_init_fails_if_directory_exists(self, runner):
        """Test that init fails if directory already exists"""
        with runner.isolated_filesystem():
            # Create the directory first
            Path('existing-project').mkdir()
            
            result = runner.invoke(cli, ['init', 'existing-project'])
            assert result.exit_code == 1
            assert 'already exists' in result.output


class TestWalletCommand:
    """Test wallet commands"""
    
    def test_wallet_create(self, runner):
        """Test wallet creation"""
        with runner.isolated_filesystem() as fs:
            # Patch the wallet module's paths to use isolated filesystem
            config_dir = Path(fs) / '.x402'
            wallets_file = config_dir / 'wallets.json'
            
            with patch('x402_cli.commands.wallet.CONFIG_DIR', config_dir), \
                 patch('x402_cli.commands.wallet.WALLETS_FILE', wallets_file):
                result = runner.invoke(cli, ['wallet', 'create', '--name', 'test-wallet', '--network', 'testnet'])
                
                assert result.exit_code == 0
                assert 'Creating wallet' in result.output
                assert 'Wallet created' in result.output
                
                # Verify wallet file was created
                assert wallets_file.exists()
                
                wallets = json.loads(wallets_file.read_text())
                assert len(wallets) == 1
                assert wallets[0]['name'] == 'test-wallet'
                assert wallets[0]['network'] == 'testnet'
    
    def test_wallet_list_empty(self, runner):
        """Test wallet list with no wallets"""
        with runner.isolated_filesystem() as fs:
            config_dir = Path(fs) / '.x402'
            wallets_file = config_dir / 'wallets.json'
            
            with patch('x402_cli.commands.wallet.CONFIG_DIR', config_dir), \
                 patch('x402_cli.commands.wallet.WALLETS_FILE', wallets_file):
                result = runner.invoke(cli, ['wallet', 'list'])
                assert result.exit_code == 0
                assert 'No wallets found' in result.output
    
    def test_wallet_list_with_wallets(self, runner):
        """Test wallet list with existing wallets"""
        with runner.isolated_filesystem() as fs:
            config_dir = Path(fs) / '.x402'
            wallets_file = config_dir / 'wallets.json'
            
            with patch('x402_cli.commands.wallet.CONFIG_DIR', config_dir), \
                 patch('x402_cli.commands.wallet.WALLETS_FILE', wallets_file):
                # Create a wallet first
                runner.invoke(cli, ['wallet', 'create', '--name', 'wallet1'])
                
                result = runner.invoke(cli, ['wallet', 'list'])
                assert result.exit_code == 0
                assert 'Wallets:' in result.output
                assert 'wallet1' in result.output


class TestFacilitatorCommand:
    """Test facilitator commands"""
    
    @patch('x402_cli.commands.facilitator.HTTPServer')
    def test_facilitator_start_creates_config(self, mock_server_class, runner):
        """Test facilitator start command creates config file"""
        mock_server = MagicMock()
        mock_server_class.return_value = mock_server
        
        with runner.isolated_filesystem() as fs:
            config_dir = Path(fs) / '.x402'
            facilitator_file = config_dir / 'facilitator.json'
            
            with patch('x402_cli.commands.facilitator.CONFIG_DIR', config_dir), \
                 patch('x402_cli.commands.facilitator.FACILITATOR_CONFIG', facilitator_file):
                # Mock KeyboardInterrupt to stop the server immediately
                mock_server.serve_forever.side_effect = KeyboardInterrupt()
                
                result = runner.invoke(cli, ['facilitator', 'start', '--port', '8080'])
                
                # Config should be created even if server is interrupted
                assert facilitator_file.exists()


class TestTestCommand:
    """Test test commands"""
    
    @patch('x402_cli.commands.test.requests.get')
    def test_test_server(self, mock_get, runner):
        """Test server health check"""
        mock_response = Mock()
        mock_response.ok = True
        mock_response.status_code = 200
        mock_response.json.return_value = {'status': 'ok'}
        mock_get.return_value = mock_response
        
        result = runner.invoke(cli, ['test', 'server', '--api', 'http://localhost:3000/health'])
        
        assert result.exit_code == 0


class TestDeployCommand:
    """Test deploy commands"""
    
    def test_deploy_without_config(self, runner):
        """Test deploy without facilitator config"""
        with runner.isolated_filesystem():
            with patch('x402_cli.commands.deploy.FACILITATOR_CONFIG', Path('.x402/facilitator.json')):
                result = runner.invoke(cli, ['deploy', '--provider', 'vercel'])
                assert result.exit_code == 1
