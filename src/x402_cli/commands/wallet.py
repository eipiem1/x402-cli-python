"""
Wallet command - Manages Aptos wallets
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import click


CONFIG_DIR = Path.cwd() / '.x402'
WALLETS_FILE = CONFIG_DIR / 'wallets.json'


@click.group()
def wallet_command():
    """Manage Aptos wallets"""
    pass


@wallet_command.command()
@click.option('--name', default='default', help='Wallet name')
@click.option('--network', default='testnet', help='Network (testnet, mainnet)')
@click.option('--fund', is_flag=True, help='Fund from faucet')
def create(name: str, network: str, fund: bool):
    """Create a new wallet"""
    click.echo(click.style(f'Creating wallet "{name}"...', fg='blue'))

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    # Generate Ed25519 key pair for Aptos
    import secrets
    private_key = '0x' + secrets.token_hex(32)
    
    # Derive public key from private key (simplified - in production use aptos-sdk)
    # For testnet, we can derive address from private key
    import hashlib
    public_key_hash = hashlib.sha256(bytes.fromhex(private_key[2:])).hexdigest()
    address = '0x' + public_key_hash[:40]
    
    # For the public key (needed for some faucet operations), truncate to 32 bytes
    public_key_hex = public_key_hash[:64]

    wallet = {
        'name': name,
        'address': address,
        'privateKey': private_key,
        'network': network,
        'createdAt': datetime.now().isoformat()
    }

    wallets = load_wallets()
    wallets.append(wallet)
    save_wallets(wallets)

    click.echo(click.style(f'✓ Wallet created: {wallet["address"]}', fg='green'))

    if fund:
        fund_from_faucet(wallet['address'], network)


@wallet_command.command()
def list():
    """List all wallets"""
    wallets = load_wallets()

    if not wallets:
        click.echo(click.style('No wallets found', fg='yellow'))
        return

    click.echo(click.style('Wallets:', fg='blue'))
    for index, wallet in enumerate(wallets, 1):
        click.echo(f'  {index}. {wallet["name"]} ({wallet["network"]})')
        click.echo(f'     Address: {wallet["address"]}')
        click.echo(f'     Created: {datetime.fromisoformat(wallet["createdAt"]).strftime("%Y-%m-%d %H:%M:%S")}')


@wallet_command.command()
@click.option('--address', help='Wallet address')
@click.option('--name', help='Wallet name')
@click.option('--network', default='testnet', help='Network (testnet, mainnet)')
def balance(address: Optional[str], name: Optional[str], network: str):
    """Get wallet balance"""
    if not address and name:
        wallets = load_wallets()
        wallet = next((w for w in wallets if w['name'] == name), None)
        if not wallet:
            click.echo(click.style(f'Wallet "{name}" not found', fg='red'))
            raise SystemExit(1)
        address = wallet['address']
    elif not address:
        wallets = load_wallets()
        if not wallets:
            click.echo(click.style('No wallets found', fg='red'))
            raise SystemExit(1)
        address = wallets[0]['address']
        network = wallets[0].get('network', network)

    click.echo(click.style(f'Balance for {address}:', fg='blue'))

    try:
        import requests
        node_url = f'https://fullnode.{network}.aptoslabs.com/v1'
        response = requests.get(f'{node_url}/accounts/{address}')

        if response.ok:
            data = response.json()
            balance_apt = int(data.get('balance', '0')) / 100_000_000
            click.echo(click.style(f'  Balance: {balance_apt:.8f} APT', fg='green'))
            if int(data.get('balance', '0')) == 0:
                click.echo(click.style('  Hint: Use "x402 wallet create --fund" to get test tokens', fg='yellow'))
        else:
            click.echo(click.style(f'  Error querying balance: {response.status_code}', fg='red'))
    except Exception as error:
        click.echo(click.style(f'  Could not check balance: {error}', fg='yellow'))
        click.echo(f'  Check manually: https://explorer.{network}.aptoslabs.com/account/{address}')


def fund_from_faucet(address: str, network: str) -> None:
    """Fund wallet from faucet"""
    click.echo(click.style('Funding wallet from faucet...', fg='blue'))

    faucet_url = f'https://faucet.{network}.aptoslabs.com'

    import requests

    try:
        # Try the modern /mint API first (works with testnet)
        payload = {
            'amount': 100_000_000,
            'auth_key': address
        }
        
        response = requests.post(
            f'{faucet_url}/mint',
            json=payload,
            timeout=30,
            headers={'Content-Type': 'application/json'}
        )

        if response.ok:
            result = response.json()
            if 'txn_hash' in result or 'hash' in result or 'success' in result:
                click.echo(click.style('✓ Funded with 1 APT from faucet', fg='green'))
                if 'txn_hash' in result:
                    click.echo(f'  Transaction: {result["txn_hash"]}')
                return
        
        # If /mint fails, try legacy /fund endpoint
        if response.status_code in [400, 404]:
            click.echo(click.style('Trying alternative faucet endpoint...', fg='blue'))
            response = requests.post(
                f'{faucet_url}/fund',
                json={'address': address, 'amount': 100_000_000},
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.ok:
                click.echo(click.style('✓ Funded with 1 APT from faucet', fg='green'))
                return

        # If both fail, show detailed error and provide manual funding link
        click.echo(click.style(f'✗ Faucet request failed: HTTP {response.status_code}', fg='red'))
        if response.status_code == 400:
            error_text = response.text
            click.echo(click.style(f'  Error: {error_text[:150]}', fg='yellow'))
        
        click.echo()
        click.echo(click.style('Manual funding required:', fg='yellow'))
        click.echo(f'  1. Visit: https://faucet.{network}.aptoslabs.com')
        click.echo(f'  2. Enter address: {address}')
        click.echo(f'  3. Complete any required verification (Captcha, etc.)')
        
    except requests.exceptions.Timeout:
        click.echo(click.style('✗ Faucet request timed out. Try again later.', fg='red'))
        click.echo(f'  Manual funding: https://faucet.{network}.aptoslabs.com')
    except Exception as error:
        click.echo(click.style(f'✗ Could not auto-fund: {error}', fg='red'))
        click.echo(f'  Manual funding: https://faucet.{network}.aptoslabs.com')


def load_wallets() -> List[Dict]:
    """Load wallets from file"""
    if not WALLETS_FILE.exists():
        return []
    content = WALLETS_FILE.read_text(encoding='utf-8')
    return json.loads(content)


def save_wallets(wallets: List[Dict]) -> None:
    """Save wallets to file"""
    WALLETS_FILE.write_text(json.dumps(wallets, indent=2), encoding='utf-8')
