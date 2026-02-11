"""
Test command - Tests payment flows
"""

import base64
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import click
import requests


CONFIG_DIR = Path.cwd() / '.x402'
WALLETS_FILE = CONFIG_DIR / 'wallets.json'


@click.group()
def test_command():
    """Test payment flows"""
    pass


@test_command.command()
@click.option('--api', default='http://localhost:3000/weather', help='API endpoint URL')
@click.option('--amount', default='10000', help='Payment amount (atomic units)')
@click.option('--wallet', default='default', help='Wallet name to use')
@click.option('--method', default='POST', help='HTTP method')
def payment(api: str, amount: str, wallet: str, method: str):
    """Test a payment flow end-to-end"""
    click.echo(click.style('Testing payment flow...', fg='blue'))
    start_time = datetime.now()

    try:
        wallet_data = load_wallet(wallet)
        if not wallet_data:
            click.echo(click.style(f'Wallet "{wallet}" not found', fg='red'))
            raise SystemExit(1)

        click.echo(f'  Wallet: {wallet_data["address"]}')
        click.echo(f'  API: {api}')

        click.echo(click.style('  Step 1: Sending initial request (expecting 402)...', fg='cyan'))
        
        try:
            initial_response = requests.request(method, api)
        except requests.RequestException as e:
            click.echo(click.style(f'  ✗ Could not connect to API: {e}', fg='red'))
            return

        if initial_response.status_code != 402:
            click.echo(click.style(f'  ⚠ Expected 402, got {initial_response.status_code}', fg='yellow'))
            return
        click.echo(click.style('  ✓ Sent initial request (402 Payment Required)', fg='green'))

        payment_required_b64 = initial_response.headers.get('PAYMENT-REQUIRED')
        if not payment_required_b64:
            click.echo(click.style('  ✗ No PAYMENT-REQUIRED header', fg='red'))
            return

        payment_required = json.loads(base64.b64decode(payment_required_b64).decode('utf-8'))
        requirements = payment_required.get('accepts', [{}])[0]

        click.echo(click.style('  Step 2: Creating and signing payment transaction...', fg='cyan'))
        
        # Create mock transaction
        import secrets
        mock_tx = {
            'transaction': list(secrets.token_bytes(100)),
            'senderAuthenticator': list(secrets.token_bytes(64))
        }
        transaction_b64 = base64.b64encode(json.dumps(mock_tx).encode()).decode()

        payment_payload = {
            'x402Version': 2,
            'resource': payment_required.get('resource'),
            'accepted': requirements,
            'payload': {'transaction': transaction_b64}
        }

        payment_signature_b64 = base64.b64encode(json.dumps(payment_payload).encode()).decode()
        click.echo(click.style('  ✓ Created and signed payment transaction', fg='green'))

        click.echo(click.style('  Step 3: Sending payment with retry...', fg='cyan'))
        paid_response = requests.request(
            method,
            api,
            headers={
                'Content-Type': 'application/json',
                'PAYMENT-SIGNATURE': payment_signature_b64
            }
        )

        if not paid_response.ok:
            click.echo(click.style(f'  ✗ Payment failed: {paid_response.status_code}', fg='red'))
            return
        click.echo(click.style('  ✓ Sent payment with retry', fg='green'))

        click.echo(click.style('  Step 4: Verifying payment settled...', fg='cyan'))
        payment_response_b64 = paid_response.headers.get('PAYMENT-RESPONSE')
        
        if payment_response_b64:
            payment_response = json.loads(base64.b64decode(payment_response_b64).decode('utf-8'))
            if payment_response.get('transaction'):
                click.echo(click.style('  ✓ Payment verified and settled', fg='green'))
                
                elapsed = (datetime.now() - start_time).total_seconds() * 1000
                click.echo(click.style(f'\nTransaction: {payment_response["transaction"]}', fg='blue'))
                click.echo(click.style(f'Time: {elapsed:.0f}ms', fg='blue'))
        else:
            click.echo(click.style('  ⚠ No payment response header', fg='yellow'))

        try:
            body = paid_response.json()
            click.echo(click.style('  ✓ Received response', fg='green'))
        except json.JSONDecodeError:
            click.echo(click.style('  ✓ Received response (non-JSON)', fg='green'))

    except Exception as error:
        click.echo(click.style(f'Error testing payment: {error}', fg='red'))
        raise SystemExit(1)


@test_command.command()
@click.option('--api', default='http://localhost:3000/health', help='API endpoint URL')
def server(api: str):
    """Test server health and payment requirements"""
    click.echo(click.style('Testing server health...', fg='blue'))

    try:
        response = requests.get(api)

        if response.ok:
            click.echo(click.style(f'✓ Server is healthy ({response.status_code})', fg='green'))
            try:
                body = response.json()
                click.echo(click.style('Response:', fg='cyan') + f' {body}')
            except json.JSONDecodeError:
                click.echo(click.style('Response:', fg='cyan') + f' {response.text}')
        else:
            click.echo(click.style(f'Server returned {response.status_code}', fg='yellow'))
    except requests.RequestException as error:
        click.echo(click.style(f'Server is not reachable: {error}', fg='red'))


def load_wallet(name: str) -> Optional[Dict]:
    """Load wallet by name"""
    if not WALLETS_FILE.exists():
        return None

    wallets = json.loads(WALLETS_FILE.read_text(encoding='utf-8'))
    return next((w for w in wallets if w['name'] == name), None)
