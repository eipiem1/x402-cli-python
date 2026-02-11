#!/usr/bin/env python3
"""
x402 CLI - Developer CLI for x402 payment-gated APIs
Python implementation of the x402 CLI tool.
"""

import click
from x402_cli.commands.init import init_command
from x402_cli.commands.wallet import wallet_command
from x402_cli.commands.facilitator import facilitator_command
from x402_cli.commands.test import test_command
from x402_cli.commands.deploy import deploy_command


@click.group()
@click.version_option(version='1.0.0', prog_name='x402')
@click.pass_context
def cli(ctx):
    """Developer CLI for x402 payment-gated APIs"""
    ctx.ensure_object(dict)


@cli.command()
@click.argument('name')
@click.option('--chain', default='aptos', help='Blockchain network')
@click.option('--framework', default='flask', help='Framework (flask, fastapi, etc.)')
def init(name, chain, framework):
    """Initialize a new x402-enabled API project"""
    init_command(name, chain, framework)


cli.add_command(wallet_command)
cli.add_command(facilitator_command)
cli.add_command(test_command)


@cli.command()
@click.option('--provider', default='vercel', help='Deployment provider (vercel, netlify)')
def deploy(provider):
    """Deploy facilitator to production"""
    deploy_command(provider)


if __name__ == '__main__':
    cli()
