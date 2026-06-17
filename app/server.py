import uvicorn
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from app.tools import register_tools
from app.resources import register_resources
from fastmcp import FastMCP

mcp = FastMCP("RAG Notes")

register_tools(mcp)
register_resources(mcp)

app = mcp.http_app(
    transport="sse",
    middleware=[
        Middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    ],
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
