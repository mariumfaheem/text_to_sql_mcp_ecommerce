import socket
import json
from typing import Any,Dict,List


class MCPClient:
    def __init__(self,url:str):
        #Parse URL to get host and port
        if url.startswith("http://"):
            url = url[7:]
        self.host,port = url.split(":")
        self.port = int(port)

    def process(self,inputs: Dict[str,Any])-> Dict[str, Any]:
        """Send a request to the MCP server"""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            # Connect to server
            sock.connect((self.host, self.port))
            # Send request
            request = str(inputs)
            sock.sendall(request.encode())

            # Get response
            response = sock.recv(4096).decode()
            try:
                return eval(response)  # Basic parsing, in production use json.loads
            except Exception as e:
                return {"error": f"Failed to parse response: {str(e)}"}
