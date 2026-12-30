from mcp.server import MCPServer

mcp = MCPServer("order-service")

ORDERS = {
    "A1001": {"status": "in-delivery", "restaurant": "Mr. Wong Noodles", "eta": "12 min"},
    "A1002": {"status": "preparing", "restaurant": "Taco House", "eta": "30 min"},
}

@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Query order status and eta according to the order number."""
    order = ORDERS.get(order_id)
    if order is None:
        return {"error": f"order not found {order_id}"}
    return order

@mcp.tool()
def list_orders() -> list[str]:
    """List order numbers of all the delivery orders"""
    return list(ORDERS.keys())

if __name__ == "__main__":
    mcp.run()