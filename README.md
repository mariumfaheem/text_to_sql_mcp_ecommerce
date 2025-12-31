
## Setup environment

```aiignore

# Create project directory
uv init sql_to_text_mcp_ecommerce
cd sql_to_text_mcp_ecommerce

# Create virtual environment
uv venv

# Activate virtual environment (macOS/Linux)
source .venv/bin/activate

# Install dependencies
uv add mcp anthropic python-dotenv

```

## To Run

```angular2html

python run server.py
python run client.py
```

This project consist of two parts;
1. mcp_client
2. mcp_server


### MCP Client

MCP Client (mcbclient/)

This folder contains the web client for the NL2SQL application.
It provides a browser-based interface where users can enter a natural-language question and see the generated SQL query and database results.

⸻

High-Level Architecture

Browser (HTML + JS)
        |
        |  POST /query (JSON)
        v
Flask Web Client (client.py)
        |
        |  TCP socket
        v
MCP Server (port 7001)
        |
        |  SQL execution + LLM
        v
Database




## Folder Structure

mcbclient/
├── client.py               # Flask web app + HTML UI
└── mcp_python_client.py    # Lightweight socket client to MCP server




## client.py — Web Client (Flask + UI)

What this file does
	•	Starts a Flask web server at http://localhost:5000
	•	Serves an HTML page with:
	•	a text area for natural-language queries
	•	a button to execute the query
	•	a results section showing:
	•	generated SQL
	•	query results as a table
	•	Forwards user queries to the MCP server and returns results to the browser

⸻

### Routes

GET /
	•	Serves the HTML user interface
	•	HTML is embedded directly in the file (HTML_TEMPLATE)

POST /query
	•	Receives JSON from the browser:

{ "query": "show me all orders" }


	•	Sends the query to the MCP server using MCPClient
	•	Returns JSON back to the browser:

{
  "sql_query": "SELECT * FROM orders;",
  "result": [ { ... }, { ... } ]
}



⸻

Browser-Side Logic (JavaScript)
	•	Uses fetch() to call /query
	•	Expects a response containing:
	•	sql_query (string)
	•	result (list of rows)
	•	Dynamically renders:
	•	the SQL query
	•	a table with results

The UI supports both response formats:
	•	result (preferred)
	•	results (fallback)

⸻

# mcp_python_client.py — MCP Socket Client

What this file does

This file defines a small Python client that talks to the MCP server using raw TCP sockets.

It acts as a bridge between:
	•	the Flask web app (client.py)
	•	the MCP server running on localhost:7001

⸻

How it works
	1.	Takes a URL like:

MCPClient("http://localhost:7001")


	2.	Extracts:
	•	host = localhost
	•	port = 7001
	3.	Opens a socket connection to the MCP server
	4.	Sends the query payload
	5.	Receives the server response
	6.	Returns the parsed response back to Flask

⸻

Current protocol (demo-friendly)
	•	Request is sent as a Python string:

"{'query': 'show me all orders'}"


	•	Response is parsed using:

eval(response)



⚠️ Note:
This approach is intentionally simple for learning and prototyping.
For production usage:
	•	Use JSON (json.dumps / json.loads)
	•	Avoid eval
	•	Handle responses larger than 4096 bytes

⸻
