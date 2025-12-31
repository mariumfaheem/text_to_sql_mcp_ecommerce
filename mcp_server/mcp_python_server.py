import asyncio
from typing import Any, Dict


class MCPServer:
    def __init__(self):
        self.app = None

    async def process(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Process the input and return a response."""
        raise NotImplementedError("Subclasses must implement process()")

    def start(self, port: int):
        """Start the MCP server on the specified port."""

        async def handle_request(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
            try:
                # Read the request
                data = await reader.read(1024)
                message = data.decode()

                # Process the request
                try:
                    inputs = eval(message)  # Basic parsing, in production use json.loads
                    if not isinstance(inputs, dict):
                        raise ValueError("Input must be a dictionary")
                except Exception as e:
                    response = {"error": f"Invalid input format: {str(e)}"}
                else:
                    response = await self.process(inputs)

                # Send the response
                writer.write(str(response).encode())
                await writer.drain()
            except Exception as e:
                # Send error response
                error_response = {"error": str(e)}
                writer.write(str(error_response).encode())
                await writer.drain()
            finally:
                writer.close()
                await writer.wait_closed()

        async def run_server():
            server = await asyncio.start_server(handle_request, 'localhost', port)
            print(f"Server running on port {port}")
            async with server:
                await server.serve_forever()

        # Run the server
        asyncio.run(run_server())