# mcp-order

A small project for learning MCP (Model Context Protocol): a food delivery order assistant.

## What is MCP?

MCP is a standard protocol between AI applications and external tools. A tool provider implements an MCP server once, and any application that supports MCP can connect to it.

## Project Structure

| File | Purpose |
|---|---|
| `server.py` | MCP server that exposes order tools and a resource (uses in-memory sample data) |
| `client.py` | MCP client that lists and calls tools without an LLM |
| `agent.py` | Chat agent that lets Claude choose and call MCP tools |

## Tools

| Tool | Parameters | Returns |
|---|---|---|
| `get_order_status` | `order_id: str` | Order status, restaurant and ETA in minutes, or a tool error if the order does not exist |
| `list_orders` | None | All order IDs |
| `cancel_order` | `order_id: str` | A confirmation message, or a tool error if the order does not exist or is not being prepared |

## Resources

| URI | Content |
|---|---|
| `orders://cancellation-policy` | Order cancellation and refund policy |

## Getting Started

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "mcp[cli]>=2,<3" anthropic
```

Run the client (no API key needed):

```bash
python client.py
```

Run the chat agent (requires an Anthropic API key):

```bash
export ANTHROPIC_API_KEY="your-api-key"
python agent.py
```

Type `exit` or `quit` to leave the chat.

There is no need to start the server separately. The client and the agent launch it as a subprocess and communicate with it over stdio.

## Key Takeaways

- Type hints generate the JSON Schema for tool parameters, and the docstring becomes the tool description.
- The client discovers tools at runtime with `list_tools()`, so the discovery code does not change when the server adds a tool.
- MCP does not depend on an LLM. Tools can be called directly from code.
- The model chooses which tools to call, but the application code executes them.
- Tools are invoked at the model's request, while the application decides when to read resources.
- Destructive actions are confirmed by the user in the agent, and business rules are enforced in the server.
- Raising `ToolError` marks a tool result as failed (`is_error`).
- A returned list is split into multiple text blocks in `content`. Use `structured_content["result"]` to get the whole list.
- This project uses MCP Python SDK v2 (`MCPServer`), whose API differs from v1 (`FastMCP`).

## Roadmap

- [x] Build the MCP server
- [x] Build the MCP client
- [x] Integrate the Claude API so the model can choose tools
- [x] Add a cancel-order tool and a resource
- [ ] Connect the server to an existing AI application