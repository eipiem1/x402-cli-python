# {{name}}

x402-enabled API project.

## Getting Started

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure your environment:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. Start the server:
   ```bash
   python server.py
   ```

## x402 CLI Commands

```bash
# Create a wallet
x402 wallet create --network testnet --fund

# Start a local facilitator
x402 facilitator start --port 3001

# Test the payment flow
x402 test payment --api http://localhost:3000/weather

# Deploy to production
x402 deploy --provider vercel
```
