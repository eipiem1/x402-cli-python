"""
Agent command - Natural language interface for x402 CLI
Uses LLM to interpret user intent and execute appropriate commands
"""

import os
import sys
import subprocess
from typing import Optional
import click

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


SYSTEM_PROMPT = """You are an AI assistant for the x402 CLI tool. Your job is to interpret natural language requests and convert them into the appropriate x402 CLI commands.

Available commands:
1. init <name> [--chain aptos] [--framework flask] - Initialize a new x402 project
2. wallet create [--name <name>] [--network testnet|mainnet] [--fund] - Create a wallet
3. wallet list - List all wallets
4. wallet balance [--name <name>] [--address <address>] - Check wallet balance
5. facilitator start [--port <port>] [--wallet <address>] - Start local facilitator
6. facilitator status - Check facilitator status
7. facilitator stop - Stop local facilitator
8. test payment [--api <url>] [--amount <amount>] [--wallet <name>] - Test payment flow
9. test server [--api <url>] - Test server health
10. deploy [--provider vercel|netlify] - Deploy facilitator

When a user gives you a natural language request, you should:
1. Identify the intent
2. Map it to the appropriate command(s)
3. Execute the command(s) using the subprocess module
4. Return the results to the user

Always ask for clarification if the request is ambiguous. Be helpful and provide context about what you're doing.
"""


class X402Agent:
    """Agent that handles natural language commands"""
    
    def __init__(self):
        self.client = None
        if HAS_OPENAI:
            api_key = os.environ.get('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
    
    def process_command(self, user_input: str) -> str:
        """Process natural language input and execute command"""
        # First, try direct command mapping for common phrases
        direct_result = self._try_direct_mapping(user_input)
        if direct_result:
            return direct_result
        
        # If no direct mapping and OpenAI is available, use LLM
        if self.client:
            return self._use_llm(user_input)
        
        # Fallback: provide help
        return self._provide_help(user_input)
    
    def _try_direct_mapping(self, user_input: str) -> Optional[str]:
        """Try to map common phrases directly to commands"""
        user_lower = user_input.lower().strip()
        
        # Initialize project
        if any(phrase in user_lower for phrase in ['create project', 'new project', 'init project', 'start project']):
            # Extract project name
            words = user_input.split()
            project_name = None
            for i, word in enumerate(words):
                if word in ['project', 'called', 'named'] and i + 1 < len(words):
                    project_name = words[i + 1].strip('"\'')
                    break
            
            if not project_name:
                return "Please specify a project name. Example: 'create a project called my-api'"
            
            return self._execute_command(['init', project_name])
        
        # Create wallet
        if any(phrase in user_lower for phrase in ['create wallet', 'new wallet', 'make wallet']):
            args = ['wallet', 'create']
            
            # Check for network
            if 'mainnet' in user_lower:
                args.extend(['--network', 'mainnet'])
            elif 'testnet' in user_lower:
                args.extend(['--network', 'testnet'])
            
            # Check for funding
            if 'fund' in user_lower:
                args.append('--fund')
            
            return self._execute_command(args)
        
        # List wallets
        if any(phrase in user_lower for phrase in ['list wallets', 'show wallets', 'view wallets', 'my wallets']):
            return self._execute_command(['wallet', 'list'])
        
        # Check balance
        if any(phrase in user_lower for phrase in ['check balance', 'wallet balance', 'see balance']):
            args = ['wallet', 'balance']
            
            # Try to extract wallet name
            words = user_lower.split()
            if 'for' in words:
                idx = words.index('for')
                if idx + 1 < len(words):
                    args.extend(['--name', words[idx + 1]])
            
            return self._execute_command(args)
        
        # Start facilitator
        if any(phrase in user_lower for phrase in ['start facilitator', 'run facilitator', 'launch facilitator']):
            args = ['facilitator', 'start']
            
            # Check for port
            if 'port' in user_lower:
                words = user_lower.split()
                for i, word in enumerate(words):
                    if word == 'port' and i + 1 < len(words):
                        try:
                            port = int(words[i + 1])
                            args.extend(['--port', str(port)])
                        except ValueError:
                            pass
            
            return self._execute_command(args)
        
        # Check facilitator status
        if any(phrase in user_lower for phrase in ['facilitator status', 'check facilitator', 'is facilitator running']):
            return self._execute_command(['facilitator', 'status'])
        
        # Test payment
        if any(phrase in user_lower for phrase in ['test payment', 'check payment', 'try payment']):
            args = ['test', 'payment']
            
            # Check for API URL
            if 'http' in user_lower:
                words = user_input.split()
                for word in words:
                    if word.startswith('http'):
                        args.extend(['--api', word])
            
            return self._execute_command(args)
        
        # Test server
        if any(phrase in user_lower for phrase in ['test server', 'check server', 'server health']):
            args = ['test', 'server']
            
            # Check for API URL
            if 'http' in user_lower:
                words = user_input.split()
                for word in words:
                    if word.startswith('http'):
                        args.extend(['--api', word])
            
            return self._execute_command(args)
        
        # Deploy
        if any(phrase in user_lower for phrase in ['deploy', 'publish', 'push to']):
            args = ['deploy']
            
            # Check for provider
            if 'vercel' in user_lower:
                args.extend(['--provider', 'vercel'])
            elif 'netlify' in user_lower:
                args.extend(['--provider', 'netlify'])
            
            return self._execute_command(args)
        
        # Help
        if any(phrase in user_lower for phrase in ['help', 'what can you do', 'commands', 'how do i']):
            return self._provide_help()
        
        return None
    
    def _use_llm(self, user_input: str) -> str:
        """Use OpenAI LLM to interpret command"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"User request: {user_input}\n\nWhat command should I execute?"}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            llm_response = response.choices[0].message.content
            
            # Parse the response to extract command
            if "Command:" in llm_response:
                command_line = llm_response.split("Command:")[1].split("\n")[0].strip()
                if command_line.startswith("x402 "):
                    command_line = command_line[5:]  # Remove 'x402 ' prefix
                
                args = command_line.split()
                return self._execute_command(args)
            
            # If no clear command, return the LLM's response
            return llm_response
            
        except Exception as e:
            return f"Error using LLM: {e}. Falling back to direct mapping."
    
    def _execute_command(self, args: list) -> str:
        """Execute x402 command and return result"""
        cmd = [sys.executable, "-m", "x402_cli.cli"] + args
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            output = result.stdout
            if result.stderr:
                output += "\n" + result.stderr
            
            if result.returncode == 0:
                return f"✓ Command executed successfully:\n{output}"
            else:
                return f"✗ Command failed (exit code {result.returncode}):\n{output}"
                
        except subprocess.TimeoutExpired:
            return "✗ Command timed out after 60 seconds"
        except Exception as e:
            return f"✗ Error executing command: {e}"
    
    def _provide_help(self, user_input: str = "") -> str:
        """Provide help information"""
        return """
I can help you use x402 CLI with natural language! Here are some examples:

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
- "test server at http://localhost:3000"

**Deployment:**
- "deploy to vercel"
- "deploy facilitator"

What would you like to do?
"""


@click.command()
@click.option('--prompt', '-p', help='Single command to execute')
def agent_command(prompt: Optional[str]):
    """AI agent - Use natural language to interact with x402"""
    agent = X402Agent()
    
    if prompt:
        # Single command mode
        click.echo(click.style("🤖 Processing: " + prompt, fg='blue'))
        result = agent.process_command(prompt)
        click.echo(result)
    else:
        # Interactive mode
        click.echo(click.style("🤖 x402 AI Agent", fg='blue', bold=True))
        click.echo("Type your request in natural language, or 'help' for examples.")
        click.echo("Type 'exit' or 'quit' to exit.\n")
        
        if not HAS_OPENAI:
            click.echo(click.style("⚠️  OpenAI not installed. Using direct command mapping only.", fg='yellow'))
        elif not os.environ.get('OPENAI_API_KEY'):
            click.echo(click.style("⚠️  OPENAI_API_KEY not set. Using direct command mapping only.", fg='yellow'))
        
        while True:
            try:
                user_input = click.prompt("You", type=str)
                
                if user_input.lower() in ['exit', 'quit', 'q']:
                    click.echo(click.style("👋 Goodbye!", fg='blue'))
                    break
                
                click.echo(click.style("🤖 Thinking...", fg='cyan'))
                result = agent.process_command(user_input)
                click.echo(result)
                click.echo()
                
            except KeyboardInterrupt:
                click.echo(click.style("\n👋 Goodbye!", fg='blue'))
                break


if __name__ == '__main__':
    agent_command()
