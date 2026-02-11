# x402 CLI

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Developer CLI for building and managing x402 payment-gated APIs on Aptos blockchain.

## Features

- **AI Agent** - Use natural language to interact with x402 CLI
- **Project scaffolding** - Initialize new payment-gated API projects with Flask templates
- **Wallet management** - Create, list, and manage Aptos wallets with automatic funding on testnet
- **Facilitator control** - Start, stop, and monitor local payment facilitators
- **Testing tools** - End-to-end testing of payment flows and server endpoints
- **Production deployment** - Deploy facilitators to Vercel or Netlify

## Installation

### From Source

```bash
pip install -e .
```

### Development Installation

```bash
git clone <repository-url>
cd x402-cli-python
pip install -e ".[dev]"
```

## Quick Start

```bash
# Create a new payment-gated API project
x402 init my-api --chain aptos --framework flask

# Create a testnet wallet with auto-funding
x402 wallet create --name dev-wallet --network testnet --fund

# Start the local payment facilitator
x402 facilitator start --port 8080

# Test the payment flow
x402 test payment --api http://localhost:5000 --amount 0.1
```

## AI Agent (Natural Language)

Use natural language to interact with x402 CLI instead of memorizing exact commands.

```bash
# Start interactive AI agent
x402 agent

# Or execute a single command
x402 agent --prompt "create a testnet wallet with funding"
x402 agent --prompt "show my wallets"
x402 agent --prompt "start facilitator on port 8080"
```

### Examples

**Project Management:**
- "create a new project called my-api"
- "initialize project named payment-gateway"

**Wallet Management:**
- "create a wallet"
- "create testnet wallet with funding"
- "show my wallets"
- "check balance"
- "check balance for wallet1"

**Facilitator:**
- "start facilitator"
- "start facilitator on port 8080"
- "check facilitator status"

**Testing:**
- "test payment to http://localhost:5000"
- "check server health"

**Deployment:**
- "deploy to vercel"
- "deploy facilitator"

### OpenAI Integration (Optional)

Set your OpenAI API key for enhanced natural language understanding:

```bash
export OPENAI_API_KEY="your-key-here"
```

Without an API key, the agent uses direct command mapping which works for common phrases.

## Commands

### `x402 init <name>`

Initialize a new x402-enabled API project.

**Options:**
- `--chain` - Blockchain network (default: `aptos`)
- `--framework` - Web framework (default: `flask`)

**Example:**
```bash
x402 init my-payment-api --chain aptos --framework flask
cd my-payment-api
```

### `x402 wallet`

Manage Aptos wallets.

```bash
# Create a new wallet
x402 wallet create --name my-wallet --network testnet --fund

# List all wallets
x402 wallet list

# Check wallet balance
x402 wallet balance --name my-wallet
x402 wallet balance --address 0x...
```

### `x402 facilitator`

Manage the local payment facilitator.

```bash
# Start the facilitator
x402 facilitator start --port 8080 --wallet 0x...

# Check facilitator status
x402 facilitator status

# Stop the facilitator
x402 facilitator stop
```

### `x402 test`

Test payment flows and API endpoints.

```bash
# Test payment flow
x402 test payment --api http://localhost:5000 --amount 0.1 --wallet my-wallet

# Test server endpoints
x402 test server --api http://localhost:5000
```

### `x402 deploy`

Deploy the facilitator to production.

```bash
# Deploy to Vercel
x402 deploy --provider vercel

# Deploy to Netlify
x402 deploy --provider netlify
```

## Development

### Building the Package

```bash
# Install build dependencies
pip install build

# Build wheel and source distribution
python -m build
```

### Code Quality

```bash
# Run linting
flake8 src

# Run type checking
mypy src

# Run tests
pytest
```

### Project Structure

```
x402-cli-python/
├── src/
│   ├── cli.py                 # Main CLI entry point
│   ├── commands/
│   │   ├── agent.py          # AI natural language agent
│   │   ├── init.py           # Initialize new projects
│   │   ├── wallet.py         # Wallet management
│   │   ├── facilitator.py    # Facilitator management
│   │   ├── test.py           # Test payment flows
│   │   └── deploy.py         # Deploy to production
│   └── templates/
│       └── flask/            # Flask template
│           ├── server.py
│           ├── requirements.txt
│           ├── .env.example
│           └── README.md
├── pyproject.toml             # Project configuration
└── README.md
```

## License

MIT License - see LICENSE file for details.
