"""
Tests for wallet command
"""
import json
from pathlib import Path
from unittest.mock import Mock, patch
import pytest

from x402_cli.commands.wallet import (
    load_wallets, save_wallets, fund_from_faucet,
    CONFIG_DIR, WALLETS_FILE
)


class TestWalletFunctions:
    """Test wallet utility functions"""
    
    def test_load_wallets_empty(self, temp_dir):
        """Test loading wallets when file doesn't exist"""
        with patch('x402_cli.commands.wallet.CONFIG_DIR', temp_dir):
            with patch('x402_cli.commands.wallet.WALLETS_FILE', temp_dir / 'wallets.json'):
                wallets = load_wallets()
                assert wallets == []
    
    def test_load_and_save_wallets(self, temp_dir):
        """Test saving and loading wallets"""
        with patch('x402_cli.commands.wallet.CONFIG_DIR', temp_dir):
            with patch('x402_cli.commands.wallet.WALLETS_FILE', temp_dir / 'wallets.json'):
                test_wallets = [
                    {
                        'name': 'test-wallet',
                        'address': '0x123',
                        'privateKey': '0xabc',
                        'network': 'testnet',
                        'createdAt': '2024-01-01T00:00:00'
                    }
                ]
                
                save_wallets(test_wallets)
                loaded = load_wallets()
                
                assert len(loaded) == 1
                assert loaded[0]['name'] == 'test-wallet'
                assert loaded[0]['address'] == '0x123'
    
    @patch('requests.post')
    def test_fund_from_faucet_success(self, mock_post, temp_dir):
        """Test funding wallet from faucet"""
        mock_response = Mock()
        mock_response.ok = True
        mock_post.return_value = mock_response
        
        # Just verify it doesn't raise
        fund_from_faucet('0x123', 'testnet')
        
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert 'faucet.testnet.aptoslabs.com' in call_args[0][0]
    
    @patch('requests.post')
    def test_fund_from_faucet_failure(self, mock_post, temp_dir):
        """Test funding wallet when faucet fails"""
        mock_response = Mock()
        mock_response.ok = False
        mock_post.return_value = mock_response
        
        # Should not raise, just show warning
        fund_from_faucet('0x123', 'testnet')
