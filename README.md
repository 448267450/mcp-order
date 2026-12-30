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

## Connect to Claude Desktop

Claude Desktop can use `server.py` directly, with no client code and no changes to the server. Complete the setup under Getting Started first. These steps were tested on macOS.

### 1. Get the absolute paths

With the virtual environment activated, run this in the project folder:

```bash
which python
echo "$PWD/server.py"
```

Use the Python inside `.venv`, because that is where the `mcp` package is installed.

### 2. Edit the config file

In Claude Desktop, open **Settings › Desktop app**, click **Manage** next to Extensions, scroll to **Local MCP servers** and click **Edit config**. On macOS the file is `~/Library/Application Support/Claude/claude_desktop_config.json`.

Add the `mcpServers` key, replacing the paths with your own:

```json
{
  "mcpServers": {
    "order-service": {
      "command": "/absolute/path/to/mcp-order/.venv/bin/python",
      "args": ["/absolute/path/to/mcp-order/server.py"]
    }
  }
}
```

If the file already has other settings, such as `preferences`, put `mcpServers` next to them inside the same outer braces, separated by a comma. The file must contain only one top-level object.

Check that the JSON is valid:

```bash
python3 -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

### 3. Restart Claude Desktop

Quit the app completely with **Cmd+Q**, then open it again. Closing the window is not enough.

### 4. Enable the server

In a new chat, click **+** › **Plugins** › **Connectors** and make sure `order-service` is switched on.

### 5. Try it

- `What is the status of A1001?`
- `Cancel order A1002`

The chat shows when a tool from `order-service` is used. Claude Desktop may ask for permission before running it. This replaces the confirmation prompt in `agent.py`.

Order data is kept in memory, so changes are lost when the server restarts and are not shared with `agent.py`.

### Troubleshooting

If `order-service` is missing or shows as failed, check **Local MCP servers** in Settings, open the server and view its logs. Common causes are invalid JSON and wrong paths.

## Key Takeaways

- Type hints generate the JSON Schema for tool parameters, and the docstring becomes the tool description.
- The client discovers tools at runtime with `list_tools()`, so the discovery code does not change when the server adds a tool.
- MCP does not depend on an LLM. Tools can be called directly from code.
- The model chooses which tools to call, but the application code executes them.
- Tools are invoked at the model's request, while the application decides when to read resources.
- Destructive actions are confirmed by the user in the agent, and business rules are enforced in the server.
- The same server works with both our own agent and Claude Desktop without any code changes.
- Raising `ToolError` marks a tool result as failed (`is_error`).
- A returned list is split into multiple text blocks in `content`. Use `structured_content["result"]` to get the whole list.
- This project uses MCP Python SDK v2 (`MCPServer`), whose API differs from v1 (`FastMCP`).

## Roadmap

- [x] Build the MCP server
- [x] Build the MCP client
- [x] Integrate the Claude API so the model can choose tools
- [x] Add a cancel-order tool and a resource
- [x] Connect the server to an existing AI application