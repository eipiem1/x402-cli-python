"""
Facilitator command - Manages facilitators
"""

import json
import random
import string
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Optional
import click
import requests


CONFIG_DIR = Path.cwd() / '.x402'
FACILITATOR_CONFIG = CONFIG_DIR / 'facilitator.json'

server_instance = None


@click.group()
def facilitator_command():
    """Manage facilitators"""
    pass


@facilitator_command.command()
@click.option('--port', default='3001', help='Port to run on')
@click.option('--wallet', help='Facilitator wallet address')
def start(port: str, wallet: Optional[str]):
    """Start local facilitator for testing"""
    global server_instance
    
    click.echo(click.style('Starting local facilitator...', fg='blue'))

    config = {
        'port': int(port),
        'network': 'testnet',
        'sponsored': True
    }

    if wallet:
        config['payTo'] = wallet

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    FACILITATOR_CONFIG.write_text(json.dumps(config, indent=2), encoding='utf-8')

    class FacilitatorHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass  # Suppress logging

        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {'status': 'ok', 'network': config['network']}
                self.wfile.write(json.dumps(response).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'Not found'}).encode())

        def do_POST(self):
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')

            if self.path == '/verify':
                try:
                    data = json.loads(body)
                    payment_payload = data.get('paymentPayload', {})
                    is_valid = bool(payment_payload.get('payload', {}).get('transaction'))
                    
                    response = {
                        'isValid': is_valid,
                        'payer': '0xplaceholder' if is_valid else None,
                        'invalidReason': None if is_valid else 'Invalid transaction'
                    }
                    
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(response).encode())
                except json.JSONDecodeError:
                    self.send_response(400)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'Invalid request'}).encode())
            
            elif self.path == '/settle':
                try:
                    data = json.loads(body)
                    mock_tx_hash = '0x' + ''.join(random.choices(string.hexdigits.lower(), k=64))
                    
                    response = {
                        'success': True,
                        'transaction': mock_tx_hash,
                        'payer': '0xplaceholder'
                    }
                    
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(response).encode())
                except json.JSONDecodeError:
                    self.send_response(400)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'Invalid request'}).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'Not found'}).encode())

    server_instance = HTTPServer(('localhost', int(port)), FacilitatorHandler)
    
    click.echo(click.style(f'✓ Facilitator running on http://localhost:{port}', fg='green'))
    click.echo(f'  Wallet: {config.get("payTo", "Using local wallet")}')
    click.echo(click.style('\nPress Ctrl+C to stop', fg='yellow'))

    try:
        server_instance.serve_forever()
    except KeyboardInterrupt:
        click.echo(click.style('\n✓ Facilitator stopped', fg='yellow'))
        server_instance.shutdown()


@facilitator_command.command()
def stop():
    """Stop local facilitator"""
    global server_instance
    if server_instance:
        server_instance.shutdown()
        click.echo(click.style('✓ Facilitator stopped', fg='yellow'))
        server_instance = None
    else:
        click.echo(click.style('No facilitator running', fg='yellow'))


@facilitator_command.command()
def status():
    """Check facilitator status"""
    if not FACILITATOR_CONFIG.exists():
        click.echo(click.style('No facilitator configuration found', fg='yellow'))
        return

    config = json.loads(FACILITATOR_CONFIG.read_text(encoding='utf-8'))
    
    click.echo(click.style('Facilitator status:', fg='blue'))
    click.echo(f'  Port: {config.get("port")}')
    click.echo(f'  Network: {config.get("network")}')
    click.echo(f'  Wallet: {config.get("payTo", "Not configured")}')
    
    try:
        response = requests.get(f'http://localhost:{config["port"]}/health')
        if response.ok:
            click.echo(click.style('  Status: Running', fg='green'))
        else:
            click.echo(click.style('  Status: Not responding', fg='red'))
    except requests.RequestException:
        click.echo(click.style('  Status: Not running', fg='red'))
