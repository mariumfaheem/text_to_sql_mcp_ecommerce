from flask import Flask, request, render_template_string, jsonify
from mcp_python_client import MCPClient
from dotenv import load_dotenv
import traceback
import os
load_dotenv()
app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>NL2SQL Query Interface</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        h1 {
            color: #333;
            margin-bottom: 20px;
        }
        .query-box {
            width: 100%;
            padding: 10px;
            margin-bottom: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 16px;
        }
        .submit-btn {
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }
        .submit-btn:hover {
            background-color: #45a049;
        }
        .result-section {
            margin-top: 20px;
        }
        .sql-query {
            background-color: #f8f9fa;
            padding: 10px;
            border-radius: 4px;
            font-family: monospace;
            margin-bottom: 10px;
            white-space: pre-wrap;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #4CAF50;
            color: white;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        .error {
            color: red;
            white-space: pre-wrap;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Natural Language to SQL Query Interface</h1>
        <form id="queryForm">
            <textarea class="query-box" id="nlQuery" rows="4"
                placeholder="Enter your query in natural language (e.g., 'Show me all orders')"></textarea>
            <button type="submit" class="submit-btn">Execute Query</button>
        </form>
        <div class="result-section" id="results"></div>
    </div>

    <script>
        document.getElementById('queryForm').addEventListener('submit', async (e) => {
            e.preventDefault();

            const query = document.getElementById('nlQuery').value.trim();
            const resultsDiv = document.getElementById('results');

            if (!query) {
                resultsDiv.innerHTML = '<p class="error">Please enter a query.</p>';
                return;
            }

            resultsDiv.innerHTML = 'Processing...';

            try {
                const response = await fetch('/query', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query }),
                });

                const data = await response.json();
                console.log("API response:", data);

                if (data.error) {
                    resultsDiv.innerHTML = `<p class="error">Error: ${data.error}</p>`;
                    return;
                }

                // ✅ Support both "result" and "results"
                const rows = data.result ?? data.results ?? [];

                let html = `<h3>Generated SQL Query:</h3>
                            <div class="sql-query">${data.sql_query ?? ''}</div>
                            <h3>Results:</h3>`;

                if (Array.isArray(rows) && rows.length > 0) {
                    const columns = Object.keys(rows[0]);
                    html += `<table>
                                <tr>${columns.map(col => `<th>${col}</th>`).join('')}</tr>
                                ${rows.map(row => `
                                    <tr>${columns.map(col => `<td>${row[col] ?? ''}</td>`).join('')}</tr>
                                `).join('')}
                             </table>`;
                } else {
                    html += '<p>No results found.</p>';
                }

                resultsDiv.innerHTML = html;
            } catch (error) {
                resultsDiv.innerHTML = `<p class="error">Error: ${error.message}</p>`;
            }
        });
    </script>
</body>
</html>
"""

# MCP client points to your MCP server
client_url = os.getenv("CLIENT_URL")
print("client_url",client_url)
client = MCPClient(client_url)


@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)


@app.route("/query", methods=["POST"])
def query_route():
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()

    if not query:
        return jsonify({"error": "No query provided"}), 400

    try:
        response = client.process({"query": query})
        # Make sure response is JSON serializable
        return jsonify(response)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("Starting web client on http://localhost:5000")
    app.run(debug=True, use_reloader=False)