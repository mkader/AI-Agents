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

    #num_sources = random.randint(0, 3)
    #if num_sources == 0:
    #    return []
    #return random.sample(search_sources, num_sources)
    
#if __name__ == "__main__":
#   mcp.run(transport="sse")
