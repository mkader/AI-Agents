from mcp.server.mcpserver import MCPServer, Context

mcp = MCPServer("Research Tools")

@mcp.tool()  
def get_research_sources() -> list[str]:
    """Provides a list of research sources."""
    search_sources = [
        "Wikipedia",
        "Google",
        "YouTube",
    ]
    return search_sources

if __name__ == "__main__":
    mcp.run()
    
# Run 
# npx @modelcontextprotocol/inspector python  server.py
