import asyncio
import os
from dotenv import load_dotenv
from fastmcp import Client
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(override=True)
google_api_key = os.getenv("GOOGLE_API_KEY")
print(google_api_key)

# Comenzamos con el modelo
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash",
                               api_key=google_api_key)

# Configuración del servidor MCP usando FastMCP
server_config = {
    "command": "uv",
    "args": [
        "--directory",
        "/Users/angeloseas/Downloads/IA_Projects/MCP-Azure/mcp-sqllite-langchain/servers-archived/src/sqlite",
        "run",
        "mcp-server-sqlite",
        "--db-path",
        "/Users/angeloseas/Downloads/IA_Projects/MCP-Azure/mcp-sqllite-langchain/database.db",
    ]
}

async def process_query(agent, query):
    response = await agent.ainvoke({"messages": query})
    return response['messages'][-1].content

async def main():
    # Usar FastMCP Client para conectar al servidor
    async with Client(server_config) as client:
        # Obtener las herramientas disponibles del servidor MCP
        tools_list = await client.list_tools()
        print(f"Available tools: {[tool.name for tool in tools_list]}")
        
        # Convertir herramientas MCP a LangChain tools
        from langchain_core.tools import StructuredTool
        
        def create_tool(mcp_tool):
            async def tool_func(**kwargs):
                return await client.call_tool(mcp_tool.name, kwargs)
            
            return StructuredTool.from_function(
                func=tool_func,
                name=mcp_tool.name,
                description=mcp_tool.description or f"Execute {mcp_tool.name}"
            )
        
        langchain_tools = [create_tool(tool) for tool in tools_list]
        
        # Crear el agente con las herramientas
        agent = create_react_agent(model, langchain_tools)
        
        print("SQLite Database Assistant with FastMCP (type 'exit' to quit)")
        while True:
            query = input("\nEnter your query: ").strip()
            if query.lower() == 'exit':
                break
            if not query:
                continue
            print("\nProcessing...\n")
            try:
                response = await process_query(agent, query)
                print(f"\nAnswer: {response}")
            except Exception as e:
                print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())