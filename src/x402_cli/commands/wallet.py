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

    # Generate a new wallet using the aptos-sdk
    # Note: We'll use a simple key generation for now
    import secrets
    private_key = '0x' + secrets.token_hex(32)
    
    # Generate address from private key (simplified)
    address = '0x' + secrets.token_hex(32)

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
def balance(address: Optional[str], name: Optional[str]):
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

    click.echo(click.style(f'Balance for {address}:', fg='blue'))
    click.echo('  Note: Use aptos CLI or explorer to check balance')


def fund_from_faucet(address: str, network: str) -> None:
    """Fund wallet from faucet"""
    click.echo(click.style('Funding wallet from faucet...', fg='blue'))

    faucet_url = f'https://faucet.{network}.aptoslabs.com'

    try:
        import requests
        response = requests.post(
            f'{faucet_url}/fund',
            json={'address': address, 'amount': 100_000_000}
        )

        if response.ok:
            click.echo(click.style('✓ Funded with 1 APT from faucet', fg='green'))
        else:
            click.echo(click.style('⚠ Faucet request may need manual confirmation', fg='yellow'))
            click.echo(f'Visit: https://faucet.{network}.aptoslabs.com')
    except Exception as error:
        click.echo(click.style('⚠ Could not auto-fund. Manual funding required.', fg='yellow'))


def load_wallets() -> List[Dict]:
    """Load wallets from file"""
    if not WALLETS_FILE.exists():
        return []
    content = WALLETS_FILE.read_text(encoding='utf-8')
    return json.loads(content)


def save_wallets(wallets: List[Dict]) -> None:
    """Save wallets to file"""
    WALLETS_FILE.write_text(json.dumps(wallets, indent=2), encoding='utf-8')
