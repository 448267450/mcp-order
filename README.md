# mcp-order

A small project for learning MCP (Model Context Protocol): a food delivery order assistant.

## What is MCP?

MCP is a standard protocol between AI applications and external tools. A tool provider implements an MCP server once, and any application that supports MCP can connect to it.

## Project Structure

| File | Purpose |
|---|---|
| `server.py` | MCP server that exposes order tools (uses in-memory sample data) |
| `client.py` | MCP client that lists and calls tools (no LLM connected yet) |

## Tools

| Tool | Parameters | Returns |
|---|---|---|
| `get_order_status` | `order_id: str` | Order status, restaurant and ETA in minutes, or an error message if the order does not exist |
| `list_orders` | None | All order IDs |

## Getting Started

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "mcp[cli]>=2,<3"
python client.py
```

There is no need to start the server separately. The client launches it as a subprocess and communicates with it over stdio.

## Key Takeaways

- Type hints generate the JSON Schema for tool parameters, and the docstring becomes the tool description.
- The client discovers tools at runtime with `list_tools()`, so the discovery code does not change when the server adds a tool.
- MCP does not depend on an LLM. Tools can be called directly from code.
- A returned list is split into multiple text blocks in `content`. Use `structured_content["result"]` to get the whole list.
- This project uses MCP Python SDK v2 (`MCPServer`), whose API differs from v1 (`FastMCP`).

## Roadmap

- [x] Build the MCP server
- [x] Build the MCP client
- [x] Integrate the Claude API so the model can choose tools
- [ ] Add a cancel-order tool and a resource
- [ ] Connect the server to an existing AI application