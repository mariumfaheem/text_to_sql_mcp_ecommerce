import os
import json
import traceback
from typing import Any, Dict, List
from dotenv import load_dotenv
from openai import OpenAI
from sqlalchemy import create_engine,text
import database
from mcp_server.mcp_python_server import MCPServer
from utils.prompts import DATABASE_PROMPT_TEMPLATE


#load environment variables
load_dotenv()

client_url_port = int(os.getenv("CLIENT_URL_PORT"))
#debug message
print("Starting NL2SQL MCP Server...")

#Initialize OpenAI Client
# Initialize OpenAI Client safely
api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_API_BASE_URL")

print("OPENAI_API_BASE_URL =", base_url)
print("OPENAI_API_KEY exists? ", bool(api_key))

kwargs = {"api_key": api_key}
if base_url:
    kwargs["base_url"] = base_url

client = OpenAI(**kwargs)

# DB engine
db_url = os.getenv("DATABASE_URL")
print("DATABASE_URL =", db_url)
engine = create_engine(db_url)

# # DB engine
# db_url = os.getenv("DATABASE_URL")
# print("DATABASE_URL =", db_url)
# engine = create_engine(db_url)

print("Initialized database.")
database.init_db()
engine = create_engine(os.getenv("DATABASE_URL"))





class NL2SQLServer(MCPServer):
    def __init__(self):
        super().__init__()
        print("Initialized NL2SQL MCP Server.")

    async def process(self, inputs:Dict[str,Any])-> Dict[str,Any]:
        print("Processing input:", inputs)

        #Get the natural language query from input
        query = inputs.get("query","")
        if not query:
            return {"error":"No query provided"}

        try:
            #Convert the natural lamguage to SQL using OpenAI
            print("Converting natural language to SQL...")
            completion = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages = [
                    {"role": "system", "content": DATABASE_PROMPT_TEMPLATE},
                    {"role": "user", "content": query}
                ]
            )
            sql_query = completion.choices[0].message.content.strip()

            # 🔎 defensive cleanup (important)
            if sql_query.startswith("```"):
                sql_query = sql_query.strip("`").replace("sql", "").strip()

            print("Generated SQL Query:", repr(sql_query))

            print("Executing SQL...")
            with engine.connect() as connection:
                result = connection.execute(text(sql_query))  # ✅ REQUIRED
                rows = result.mappings().all()  # ✅ clean dict output

            print(f"Returned {len(rows)} rows")
            print("rows",rows)
            return {
                "sql_query": sql_query,
                "result": rows
            }

        except Exception as e:
            print("Error processing query:", str(e))
            traceback.print_exc()
            return {"error": str(e)}


if __name__ == "__main__":
    print("Starting NL2SQL MCP Server...")
    server = NL2SQLServer()
    server.start(client_url_port)