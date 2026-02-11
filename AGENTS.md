# x402-cli-python

This is a Python implementation of the x402 CLI tool for developing payment-gated APIs.

## Project Structure

```
x402-cli-python/
├── src/
│   ├── cli.py                 # Main CLI entry point
│   ├── commands/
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
├── requirements.txt
├── setup.py
└── README.md
```

## Commands

See README.md for full command documentation.
