import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def main():
    print("Starting sql-to-text-mcp-ecommerce...")

    # Start MCP server
    print("Starting MCP server on port 7001...")
    mcp_server = subprocess.Popen(
        [sys.executable, "mcp_server/server.py"],
        cwd=BASE_DIR
    )

    # Give the server a moment to start
    time.sleep(2)

    # Start Web client (Flask)
    print("Starting Web client on port 5000...")
    web_client = subprocess.Popen(
        [sys.executable, "mcp_client/client.py"],
        cwd=BASE_DIR
    )

    print("\nSystem is running:")
    print("• MCP server → http://localhost:7001")
    print("• Web client → http://localhost:5000")
    print("\nPress CTRL+C to stop everything.\n")

    try:
        # Wait for both processes
        mcp_server.wait()
        web_client.wait()
    except KeyboardInterrupt:
        print("\nShutting down...")
        mcp_server.terminate()
        web_client.terminate()

if __name__ == "__main__":
    main()