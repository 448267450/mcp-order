from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

mcp = MCPServer("order-service")

ORDERS = {
    "A1001": {"status": "out_for_delivery", "restaurant": "Mr. Wong Noodles", "eta_minutes": 12},
    "A1002": {"status": "preparing", "restaurant": "Taco House", "eta_minutes": 30},
}


def find_order(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        raise ToolError(f"Order {order_id} not found")
    return order


@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Get the status, restaurant and ETA of a food delivery order."""
    return find_order(order_id)


@mcp.tool()
def list_orders() -> list[str]:
    """List all food delivery order IDs."""
    return list(ORDERS.keys())


@mcp.tool(annotations=ToolAnnotations(destructive_hint=True))
def cancel_order(order_id: str) -> str:
    """Cancel a food delivery order. Only orders that are still preparing can be cancelled."""
    order = find_order(order_id)
    if order["status"] != "preparing":
        raise ToolError(f"Order {order_id} is {order['status']} and cannot be cancelled")
    order["status"] = "cancelled"
    return f"Order {order_id} has been cancelled"


@mcp.resource("orders://cancellation-policy")
def cancellation_policy() -> str:
    """The order cancellation policy."""
    return "Orders can be cancelled only while preparing. Cancelled orders are refunded in 3-5 business days."


if __name__ == "__main__":
    mcp.run()