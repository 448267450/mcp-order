import asyncio
import sys
from mcp import Client, StdioServerParameters

server = StdioServerParameters(command=sys.executable, args=["server.py"])

async def main():
    async with Client(server) as client:
        listed = await client.list_tools()
        for tool in listed.tools:
            print("Tool name:", tool.name)
            print("Specification:", tool.description)
            print("Parameter:", tool.input_schema)
            
        # result = await client.call_tool("get_order_status", {"order_id": "A1001"})
        # print("Result:", result.content[0].text)
        
        result = await client.call_tool("list_orders", {})
        print("Order List:", result.structured_content["result"])
        
asyncio.run(main())