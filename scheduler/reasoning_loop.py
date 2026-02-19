import subprocess
import sys
from pathlib import Path

# Vault path
VAULT_PATH = Path(__file__).parent.parent

# Run Claude CLI to process tasks
def run_reasoning_loop():
    print("Starting reasoning loop...")

    # Process Needs_Action folder
    result = subprocess.run(
        ['claude.cmd', 'code', 'process', str(VAULT_PATH / 'Needs_Action')],
        capture_output=True,
        text=True
    )

    print(f"Exit code: {result.returncode}")
    print(f"Output: {result.stdout}")

    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(1)

if __name__ == '__main__':
    run_reasoning_loop()