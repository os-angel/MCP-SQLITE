import asyncio
import os
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(override=True)
google_api_key= os.getenv("GOOGLE_API_KEY")
print(google_api_key)

# Comenzamos con el modelo
model = ChatGoogleGenerativeAI(model = "gemini-2.5-flash",
                               api_key = google_api_key )

# Parámetros del server 
server_params = StdioServerParameters(
    command="uv",
    args = [
        "--directory",
        "/Users/angeloseas/Downloads/IA_Projects/MCP-Azure/mcp-sqllite-langchain/servers-archived/src/sqlite",
        "run",
        "mcp-server-sqlite",
        "--db-path",
        "/Users/angeloseas/Downloads/IA_Projects/MCP-Azure/mcp-sqllite-langchain/database.db",

    ]
)

async def process_query(agent, query):
    response = await agent.ainvoke({"messages":query})
    return response['messages'][-1].content

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            agent = create_react_agent(model, tools)
            print("SQLite Database asisten (type 'exit' to quit)")
            while True:
                query = input("\nEnter your query: ").strip()
                if query.lower() == 'exit':
                    break
                if not query:
                    continue
                print("\nProcessing...\n")
                response = await process_query(agent, query)
                print(f"\nAnswer: {response}")

if __name__ == "__main__":
    asyncio.run(main())