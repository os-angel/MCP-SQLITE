# SQLite MCP LangChain Integration

Este proyecto integra un servidor MCP (Model Context Protocol) con SQLite y LangChain para crear un asistente conversacional que puede interactuar con bases de datos SQLite usando lenguaje natural.

## ¿Qué hace el código?

### Arquitectura General

El código implementa un agente conversacional que puede:
1. **Conectarse a una base de datos SQLite** a través de un servidor MCP
2. **Interpretar consultas en lenguaje natural** y convertirlas en operaciones de base de datos
3. **Ejecutar operaciones SQL** de forma segura
4. **Proporcionar respuestas conversacionales** basadas en los resultados

### Componentes Principales

#### 1. Configuración del Modelo (`líneas 14-16`)
```python
model = ChatGoogleGenerativeAI(model = "gemini-2.5-flash",
                               api_key = google_api_key)
```
- Utiliza **Gemini 2.5 Flash** de Google como modelo de lenguaje
- El API key se carga desde variables de entorno para seguridad

#### 2. Parámetros del Servidor MCP (`líneas 19-30`)
```python
server_params = StdioServerParameters(
    command="uv",
    args = [
        "--directory", "/path/to/sqlite/server",
        "run", "mcp-server-sqlite",
        "--db-path", "/path/to/database.db"
    ]
)
```
- Configura la conexión al servidor SQLite MCP usando `uv` como gestor de paquetes
- Especifica la ruta al servidor MCP y la base de datos SQLite

#### 3. Función de Procesamiento (`líneas 31-33`)
```python
async def process_query(agent, query):
    response = await agent.ainvoke({"messages":query})
    return response['messages'][-1].content
```
- Procesa las consultas del usuario a través del agente LangChain
- Extrae la respuesta final del agente

#### 4. Función Principal (`líneas 35-53`)
- Establece la **sesión MCP**: Conecta con el servidor SQLite
- Carga las **herramientas MCP**: Funciones para interactuar con la base de datos
- Crea el **agente ReAct**: Combina el modelo de lenguaje con las herramientas
- Implementa el **bucle conversacional**: Interfaz de línea de comandos

### Flujo de Funcionamiento

1. **Inicialización**: Se conecta al servidor MCP SQLite
2. **Carga de herramientas**: Obtiene las funciones disponibles para base de datos
3. **Creación del agente**: Combina el modelo Gemini con las herramientas SQLite
4. **Conversación**: 
   - Usuario ingresa consulta en lenguaje natural
   - Agente interpreta la consulta
   - Ejecuta operaciones SQL necesarias
   - Devuelve respuesta en lenguaje natural

### Casos de Uso

- **Consultas SELECT**: "Muéstrame todos los usuarios activos"
- **Análisis de datos**: "¿Cuál es el promedio de ventas por mes?"
- **Operaciones CRUD**: "Agrega un nuevo producto con nombre X"
- **Consultas complejas**: "Encuentra los clientes que más han comprado este año"

## Instalación y Uso

### Prerrequisitos
- Python 3.8+
- UV package manager
- SQLite database
- Google API key para Gemini

### Configuración
1. Clona el repositorio
2. Instala dependencias: `uv sync`
3. Configura tu `GOOGLE_API_KEY` en un archivo `.env`
4. Ejecuta: `uv run sqlite_mcp_v2.py`

### Estructura del Proyecto
```
mcp-sqllite-langchain/
├── sqlite_mcp_langchain/
│   └── sqlite_mcp_v2.py      # Código principal
├── servers-archived/
│   └── src/sqlite/           # Servidor MCP SQLite
├── database.db              # Base de datos SQLite
└── README.md                # Esta documentación
```

## ¿Por qué LangChain en este proyecto?

### El Problema sin LangChain
Los modelos de lenguaje (como Gemini) solo pueden procesar texto, pero para interactuar con bases de datos necesitan:
- Ejecutar consultas SQL
- Interpretar resultados
- Tomar decisiones basadas en datos
- Manejar errores de conexión

### La Solución: Patrón ReAct con LangChain

**LangChain** actúa como el "cerebro ejecutivo" que:
1. **Razona** sobre la consulta del usuario
2. **Actúa** llamando herramientas específicas (MCP tools)
3. **Observa** los resultados
4. **Repite** el ciclo hasta resolver la consulta

```python
# El agente ReAct en acción:
agent = create_react_agent(model, tools)
# 1. Usuario: "¿Cuántos usuarios hay?"
# 2. Agente piensa: "Necesito consultar la tabla users"  
# 3. Agente actúa: ejecuta "SELECT COUNT(*) FROM users"
# 4. Agente observa: resultado = 150
# 5. Agente responde: "Hay 150 usuarios en total"
```

### Diferencias de Implementación

#### **Versión MCP SDK** (`sqlite_mcp_v2.py`)
```python
tools = await load_mcp_tools(session)  # ✨ Conversión automática
agent = create_react_agent(model, tools)
```
- **Ventaja**: Usa `langchain_mcp_adapters` oficial
- **Simplicidad**: Una línea para convertir herramientas MCP → LangChain
- **Robustez**: Manejo automático de tipos y errores

#### **Versión FastMCP** (`sqlite_fastmcp_v2.py`)
```python
def create_tool(mcp_tool):
    async def tool_func(**kwargs):
        return await client.call_tool(mcp_tool.name, kwargs)
    
    return StructuredTool.from_function(
        func=tool_func,
        name=mcp_tool.name,
        description=mcp_tool.description
    )

langchain_tools = [create_tool(tool) for tool in tools_list]  # ✨ Conversión manual
```
- **Control**: Conversión personalizada de herramientas
- **Flexibilidad**: Puedes modificar cómo se mapean las herramientas
- **Modernidad**: Usa FastMCP más reciente

### ¿Por qué no usar MCP directamente?

**Sin LangChain** tendrías que:
```python
# Código complejo y propenso a errores
if "usuarios" in query:
    result = await client.call_tool("execute_query", {"sql": "SELECT COUNT(*) FROM users"})
elif "productos" in query:
    result = await client.call_tool("list_tables", {})
# ... cientos de condiciones if/else
```

**Con LangChain ReAct**:
```python
# El agente decide automáticamente qué herramientas usar
response = await agent.ainvoke({"messages": query})
```

### Flujo Completo del Sistema

```
[Usuario] 
    ↓ "Muestra las ventas del último mes"
[LangChain Agent]
    ↓ Analiza y planifica
[MCP Tools] 
    ↓ Ejecuta: SELECT * FROM sales WHERE date > '2024-12-01'
[SQLite DB]
    ↓ Retorna datos
[LangChain Agent]
    ↓ Formatea respuesta
[Usuario] 
    ↓ "Encontré 47 ventas por un total de $12,340"
```

## Tecnologías Utilizadas

- **LangChain**: Framework para aplicaciones de IA con capacidad de razonamiento
- **MCP (Model Context Protocol)**: Protocolo para herramientas de IA
- **FastMCP**: Biblioteca moderna para clientes/servidores MCP
- **Google Gemini**: Modelo de lenguaje
- **SQLite**: Base de datos ligera
- **UV**: Gestor de paquetes Python moderno

## Características

- ✅ Interfaz conversacional intuitiva
- ✅ Conexión segura a SQLite via MCP
- ✅ Procesamiento asíncrono
- ✅ Manejo de errores robusto
- ✅ Arquitectura modular y extensible