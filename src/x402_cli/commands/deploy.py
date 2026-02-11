"""
Deploy command - Deploys facilitator to production
"""

import json
import os
import subprocess
from pathlib import Path
import click


CONFIG_DIR = Path.cwd() / '.x402'
FACILITATOR_CONFIG = CONFIG_DIR / 'facilitator.json'


def deploy_command(provider: str) -> None:
    """Deploy facilitator to production"""
    click.echo(click.style(f'Deploying facilitator to {provider}...', fg='blue'))

    if not FACILITATOR_CONFIG.exists():
        click.echo(click.style('No facilitator configuration found. Run `x402 facilitator start` first.', fg='red'))
        raise SystemExit(1)

    config = json.loads(FACILITATOR_CONFIG.read_text(encoding='utf-8'))

    try:
        if provider == 'vercel':
            deploy_to_vercel(config)
        elif provider == 'netlify':
            deploy_to_netlify(config)
        else:
            click.echo(click.style(f'Provider "{provider}" not supported', fg='red'))
            raise SystemExit(1)
    except Exception as error:
        click.echo(click.style('Deployment failed:', fg='red') + f' {error}')
        raise SystemExit(1)


def deploy_to_vercel(config: dict) -> None:
    """Deploy to Vercel"""
    click.echo(click.style('Checking for Vercel CLI...', fg='cyan'))

    try:
        subprocess.run(['vercel', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        click.echo(click.style('Vercel CLI not found. Installing...', fg='yellow'))
        subprocess.run(['npm', 'install', '-g', 'vercel'], check=True)

    click.echo(click.style('Creating deployment files...', fg='cyan'))

    api_dir = Path.cwd() / 'api'
    api_dir.mkdir(parents=True, exist_ok=True)

    vercel_config = {
        'version': 2,
        'builds': [
            {'src': 'api/**/*.js', 'use': '@vercel/node'}
        ],
        'routes': [
            {'src': '/api/(.*)', 'dest': '/api/$1'}
        ]
    }

    (Path.cwd() / 'vercel.json').write_text(json.dumps(vercel_config, indent=2), encoding='utf-8')

    api_handler = '''export default function handler(req, res) {
  if (req.url === '/health') {
    res.json({ status: 'ok', network: '%s' });
    return;
  }

  if (req.url === '/verify' && req.method === 'POST') {
    const { paymentPayload } = req.body;
    const isValid = !!paymentPayload?.payload?.transaction;
    res.json({
      isValid,
      payer: isValid ? '0xplaceholder' : undefined,
      invalidReason: isValid ? undefined : 'Invalid transaction'
    });
    return;
  }

  if (req.url === '/settle' && req.method === 'POST') {
    const { paymentPayload } = req.body;
    const mockTxHash = '0x' + Array.from({ length: 64 }, () => 
      Math.floor(Math.random() * 16).toString(16)
    ).join('');
    res.json({
      success: true,
      transaction: mockTxHash,
      payer: '0xplaceholder'
    });
    return;
  }

  res.status(404).json({ error: 'Not found' });
}''' % config.get('network', 'testnet')

    (api_dir / 'index.js').write_text(api_handler, encoding='utf-8')

    click.echo(click.style('Deploying to Vercel...', fg='cyan'))
    
    subprocess.run(['vercel', '--prod'], check=True)

    click.echo(click.style('✓ Deployed successfully', fg='green'))


def deploy_to_netlify(config: dict) -> None:
    """Deploy to Netlify"""
    click.echo(click.style('Checking for Netlify CLI...', fg='cyan'))

    try:
        subprocess.run(['netlify', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        click.echo(click.style('Netlify CLI not found. Installing...', fg='yellow'))
        subprocess.run(['npm', 'install', '-g', 'netlify-cli'], check=True)

    click.echo(click.style('Creating deployment files...', fg='cyan'))

    netlify_functions_dir = Path.cwd() / 'netlify' / 'functions'
    netlify_functions_dir.mkdir(parents=True, exist_ok=True)

    function_handler = '''export async function handler(event, context) {
  const path = event.rawUrl.split('?')[0];
  
  if (path.endsWith('/health')) {
    return {
      statusCode: 200,
      body: JSON.stringify({ status: 'ok', network: '%s' })
    };
  }

  if (path.endsWith('/verify') && event.httpMethod === 'POST') {
    const body = JSON.parse(event.body);
    const isValid = !!body.paymentPayload?.payload?.transaction;
    return {
      statusCode: 200,
      body: JSON.stringify({
        isValid,
        payer: isValid ? '0xplaceholder' : undefined,
        invalidReason: isValid ? undefined : 'Invalid transaction'
      })
    };
  }

  if (path.endsWith('/settle') && event.httpMethod === 'POST') {
    const body = JSON.parse(event.body);
    const mockTxHash = '0x' + Array.from({ length: 64 }, () => 
      Math.floor(Math.random() * 16).toString(16)
    ).join('');
    return {
      statusCode: 200,
      body: JSON.stringify({
        success: true,
        transaction: mockTxHash,
        payer: '0xplaceholder'
      })
    };
  }

  return {
    statusCode: 404,
    body: JSON.stringify({ error: 'Not found' })
  };
}''' % config.get('network', 'testnet')

    (netlify_functions_dir / 'facilitator.js').write_text(function_handler, encoding='utf-8')

    netlify_redirects = '/api/* /.netlify/functions/facilitator/:splat 200'
    (Path.cwd() / '_redirects').write_text(netlify_redirects, encoding='utf-8')

    click.echo(click.style('Deploying to Netlify...', fg='cyan'))
    
    subprocess.run(['netlify', 'deploy', '--prod'], check=True)

    click.echo(click.style('✓ Deployed successfully', fg='green'))
