import asyncio
import sys

from anthropic import AsyncAnthropic
from mcp import Client, StdioServerParameters

MODEL = "claude-sonnet-5-6"
server = StdioServerParameters(command=sys.executable, args=["server.py"])
llm = AsyncAnthropic()


async def ask(mcp_client, tools, destructive, system, messages):
    while True:
        response = await llm.messages.create(
            model=MODEL,
            max_tokens=4096,
            tools=tools,
            messages=messages,
            system=system,
        )
        messages.append({"role": "assistant", "content": response.content})
        
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            print(f" [Call tool] {block.name}({block.input})")
            if block.name in destructive:
                answer = input(f"  Confirm {block.name}({block.input})? [y/N] ")
                if answer.strip().lower() != "y":
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": "The user declined this action.",
                        "is_error": True,
                    })
                    continue
            result = await mcp_client.call_tool(block.name, block.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": "\n".join(c.text for c in result.content if c.type == "text"),
                "is_error": bool(result.is_error),
            })
        messages.append({"role": "user", "content": tool_results})
        
        
async def main():
    async with Client(server) as mcp_client:
        listed = await mcp_client.list_tools()
        tools = [
            {
                "name": t.name,
                "description": t.description or "",
                "input_schema": t.input_schema,
            }
            for t in listed.tools
        ]
        
        destructive = {
            t.name for t in listed.tools
            if t.annotations and t.annotations.destructive_hint
        }

        policy = await mcp_client.read_resource("orders://cancellation-policy")
        system = "You are a food delivery order assistant.\n" + policy.contents[0].text
        
        messages = []
        while True:
            question = input("\nYou: ").strip()
            if question in ("exit", "quit"):
                break
            if not question:
                continue
            messages.append({"role": "user", "content": question})
            print("Assistant:", await ask(mcp_client, tools, destructive, system, messages))
        
        
if __name__ == "__main__":
    asyncio.run(main())