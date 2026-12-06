
from mcp.server.fastmcp import FastMCP
from tools import get_service_fee

mcp = FastMCP("City Services")


@mcp.tool()
def lookup_fee(service: str) -> dict:
    """Retrieve the fee of a fictional city service.

    Args:
        service: wohnsitzummeldung, parkkarte
            or wohnsitzbescheinigung.
    """
    return get_service_fee(service)


if __name__ == "__main__":
    mcp.run(transport="stdio")
