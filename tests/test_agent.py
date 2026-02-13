"""
Tests for X402 Agent mode
"""
import os
import sys
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, call
import pytest
from click.testing import CliRunner

from x402_cli.commands.agent import X402Agent, HAS_LITELLM


class TestX402Agent:
    """Test X402Agent class"""

    def test_agent_initialization(self):
        """Test agent initialization with default settings"""
        with patch.dict(os.environ, {}, clear=True):
            agent = X402Agent()
            assert agent.model == 'openai/gpt-3.5-turbo'
            assert agent.api_key is None
            assert agent.has_llm == False

    def test_agent_initialization_with_env_vars(self):
        """Test agent initialization with environment variables"""
        with patch.dict(os.environ, {'LLM_MODEL': 'openai/gpt-4', 'LLM_API_KEY': 'test-key'}):
            agent = X402Agent()
            assert agent.model == 'openai/gpt-4'
            assert agent.api_key == 'test-key'
            assert agent.has_llm == HAS_LITELLM

    def test_agent_initialization_with_litellm(self):
        """Test agent initialization when litellm is available"""
        with patch.dict(os.environ, {'LLM_API_KEY': 'test-key'}):
            with patch('x402_cli.commands.agent.HAS_LITELLM', True):
                agent = X402Agent()
                assert agent.has_llm == True

    def test_agent_initialization_without_litellm(self):
        """Test agent initialization when litellm is not available"""
        with patch.dict(os.environ, {'LLM_API_KEY': 'test-key'}):
            with patch('x402_cli.commands.agent.HAS_LITELLM', False):
                agent = X402Agent()
                assert agent.has_llm == False


class TestDirectCommandMapping:
    """Test direct command mapping in agent"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = X402Agent()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_init_project_direct_mapping(self, mock_run):
        """Test direct mapping for init project command"""
        mock_run.return_value = Mock(returncode=0, stdout='Project created successfully', stderr='')
        
        result = self.agent.process_command('create project my-api')
        
        assert 'Project created successfully' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_init_project_with_new(self, mock_run):
        """Test direct mapping for init with 'new' keyword"""
        mock_run.return_value = Mock(returncode=0, stdout='Project created', stderr='')
        
        result = self.agent.process_command('new project my-api')
        
        assert 'Project created' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_init_project_with_called(self, mock_run):
        """Test direct mapping for 'create a new project called my-api' (bug fix)"""
        mock_run.return_value = Mock(returncode=0, stdout='Project created', stderr='')
        
        result = self.agent.process_command('create a new project called my-api')
        
        assert 'Project created' in result
        mock_run.assert_called_once()
        called_args = mock_run.call_args[0][0]
        assert 'my-api' in called_args
        assert 'called' not in called_args

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_init_project_with_named(self, mock_run):
        """Test direct mapping for 'create project named my-api'"""
        mock_run.return_value = Mock(returncode=0, stdout='Project created', stderr='')
        
        result = self.agent.process_command('create project named my-api')
        
        assert 'Project created' in result
        mock_run.assert_called_once()
        called_args = mock_run.call_args[0][0]
        assert 'my-api' in called_args
        assert 'named' not in called_args

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_create_wallet_direct_mapping(self, mock_run):
        """Test direct mapping for create wallet command"""
        mock_run.return_value = Mock(returncode=0, stdout='Wallet created', stderr='')
        
        result = self.agent.process_command('create wallet')
        
        assert 'Wallet created' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_create_wallet_with_funding(self, mock_run):
        """Test direct mapping for create wallet with funding"""
        mock_run.return_value = Mock(returncode=0, stdout='Wallet created', stderr='')
        
        result = self.agent.process_command('create wallet with funding')
        
        assert 'Wallet created' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_create_wallet_with_network(self, mock_run):
        """Test direct mapping for create wallet with network"""
        mock_run.return_value = Mock(returncode=0, stdout='Wallet created', stderr='')
        
        result = self.agent.process_command('create wallet testnet')
        
        assert 'Wallet created' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_list_wallets_direct_mapping(self, mock_run):
        """Test direct mapping for list wallets command"""
        mock_run.return_value = Mock(returncode=0, stdout='Wallets:\n- wallet1\n- wallet2', stderr='')
        
        result = self.agent.process_command('list wallets')
        
        assert 'Wallets:' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_check_balance_direct_mapping(self, mock_run):
        """Test direct mapping for check balance command"""
        mock_run.return_value = Mock(returncode=0, stdout='Balance: 100.5 APT', stderr='')
        
        result = self.agent.process_command('check balance')
        
        assert 'Balance:' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_check_balance_with_wallet_name(self, mock_run):
        """Test direct mapping for check balance with wallet name"""
        mock_run.return_value = Mock(returncode=0, stdout='Balance: 50 APT', stderr='')
        
        result = self.agent.process_command('check balance for wallet1')
        
        assert 'Balance:' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_start_facilitator_direct_mapping(self, mock_run):
        """Test direct mapping for start facilitator command"""
        mock_run.return_value = Mock(returncode=0, stdout='Facilitator started on port 8080', stderr='')
        
        result = self.agent.process_command('start facilitator')
        
        assert 'Facilitator started' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_start_facilitator_with_port(self, mock_run):
        """Test direct mapping for start facilitator with port"""
        mock_run.return_value = Mock(returncode=0, stdout='Facilitator started on port 3000', stderr='')
        
        result = self.agent.process_command('start facilitator on port 3000')
        
        assert 'Facilitator started' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_facilitator_status_direct_mapping(self, mock_run):
        """Test direct mapping for facilitator status command"""
        mock_run.return_value = Mock(returncode=0, stdout='Facilitator is running', stderr='')
        
        result = self.agent.process_command('facilitator status')
        
        assert 'Facilitator is running' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_test_payment_direct_mapping(self, mock_run):
        """Test direct mapping for test payment command"""
        mock_run.return_value = Mock(returncode=0, stdout='Payment successful', stderr='')
        
        result = self.agent.process_command('test payment')
        
        assert 'Payment successful' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_test_server_direct_mapping(self, mock_run):
        """Test direct mapping for test server command"""
        mock_run.return_value = Mock(returncode=0, stdout='Server is healthy', stderr='')
        
        result = self.agent.process_command('test server')
        
        assert 'Server is healthy' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_deploy_direct_mapping(self, mock_run):
        """Test direct mapping for deploy command"""
        mock_run.return_value = Mock(returncode=0, stdout='Deployed to Vercel', stderr='')
        
        result = self.agent.process_command('deploy')
        
        assert 'Deployed to Vercel' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_deploy_to_netlify(self, mock_run):
        """Test direct mapping for deploy to netlify"""
        mock_run.return_value = Mock(returncode=0, stdout='Deployed to Netlify', stderr='')
        
        result = self.agent.process_command('deploy to netlify')
        
        assert 'Deployed to Netlify' in result
        mock_run.assert_called_once()

    def test_help_direct_mapping(self):
        """Test direct mapping for help command"""
        result = self.agent.process_command('help')
        
        assert 'I can help you use x402 CLI' in result
        assert 'create a new project' in result
        assert 'create a wallet' in result

    def test_ambiguous_request(self):
        """Test handling of ambiguous requests"""
        result = self.agent.process_command('do something')
        
        assert result is not None
        assert 'I can help you use x402 CLI' in result

    def test_unknown_command(self):
        """Test handling of unknown commands"""
        result = self.agent.process_command('something completely different')
        
        assert result is not None
        assert 'I can help you use x402 CLI' in result

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_wallet_balance_with_address(self, mock_run):
        """Test direct mapping for wallet balance with address"""
        mock_run.return_value = Mock(returncode=0, stdout='Balance: 0 APT', stderr='')
        
        result = self.agent.process_command('check balance for address 0x123')
        
        assert 'Balance:' in result
        mock_run.assert_called_once()


class TestCommandExecution:
    """Test command execution in agent"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = X402Agent()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_execute_command_success(self, mock_run):
        """Test successful command execution"""
        mock_run.return_value = Mock(
            returncode=0,
            stdout='Command executed',
            stderr=''
        )
        
        result = self.agent._execute_command(['wallet', 'create', '--name', 'test'])
        
        assert 'Command executed successfully' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_execute_command_failure(self, mock_run):
        """Test failed command execution"""
        mock_run.return_value = Mock(
            returncode=1,
            stdout='',
            stderr='Error occurred'
        )
        
        result = self.agent._execute_command(['wallet', 'create'])
        
        assert 'Command failed' in result
        assert 'exit code 1' in result

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_execute_command_timeout(self, mock_run):
        """Test command timeout handling"""
        mock_run.side_effect = Exception("Timeout")
        
        result = self.agent._execute_command(['wallet', 'create'])
        
        assert 'Error executing command' in result

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_execute_command_with_output(self, mock_run):
        """Test command execution with output"""
        mock_run.return_value = Mock(
            returncode=0,
            stdout='stdout output',
            stderr='stderr output'
        )
        
        result = self.agent._execute_command(['wallet', 'list'])
        
        assert 'stdout output' in result
        assert 'stderr output' in result


class TestHelpFunctionality:
    """Test help functionality in agent"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = X402Agent()

    def test_provide_help(self):
        """Test help text generation"""
        result = self.agent._provide_help()
        
        assert 'I can help you use x402 CLI' in result
        assert 'create a new project' in result
        assert 'create a wallet' in result
        assert 'start facilitator' in result
        assert 'test payment' in result
        assert 'deploy to vercel' in result

    def test_provide_help_with_input(self):
        """Test help text with additional input"""
        result = self.agent._provide_help('some input')
        
        assert 'I can help you use x402 CLI' in result
        assert 'create a new project' in result

    def test_process_command_help(self):
        """Test help command processing"""
        result = self.agent.process_command('help')
        
        assert 'I can help you use x402 CLI' in result
        assert 'create a new project' in result


class TestAgentIntegration:
    """Test agent integration with CLI"""

    def setup_method(self):
        """Set up test fixtures"""
        self.runner = CliRunner()
        self.agent = X402Agent()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_agent_process_command_integration(self, mock_run):
        """Test agent process_command integration with subprocess"""
        mock_run.return_value = Mock(returncode=0, stdout='Wallet created successfully', stderr='')
        
        result = self.agent.process_command('create wallet')
        
        assert 'Wallet created' in result
        mock_run.assert_called_once()

    @patch('x402_cli.commands.agent.subprocess.run')
    def test_agent_multiple_commands(self, mock_run):
        """Test agent processing multiple commands"""
        mock_run.return_value = Mock(returncode=0, stdout='Wallet created', stderr='')
        
        result1 = self.agent.process_command('create wallet')
        result2 = self.agent.process_command('list wallets')
        
        assert 'Wallet created' in result1
        assert 'Wallet created' in result2
        assert mock_run.call_count == 2

    def test_agent_with_no_llm(self):
        """Test agent behavior when LLM is not available"""
        with patch.dict(os.environ, {}, clear=True):
            with patch('x402_cli.commands.agent.HAS_LITELLM', False):
                agent = X402Agent()
                result = agent.process_command('create wallet')
                
                # With no LLM, the agent will try to execute the command
                # which should succeed since we're in a test environment
                assert 'Wallet created' in result
