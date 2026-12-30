import os
from typing import Any
import httpx
from fastmcp import Context, FastMCP

FASTAPI_BASE_URL = os.getenv("FASTAPI_BASE_URL", "http://127.0.0.1:8001")
MCP_HOST = os.getenv("MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.getenv("MCP_PORT", "8000"))

mcp = FastMCP("budget API proxy")


@mcp.tool()
async def login(
    username: str,
    password: str,
    ctx: Context,
) -> dict[str, Any]:
    async with httpx.AsyncClient(base_url=FASTAPI_BASE_URL) as client:
        response = await client.post(
            "/auth/login",
            data={
                "username": username,
                "password": password,
            },
        )

    response.raise_for_status()
    token = response.json()["token"]
    await ctx.set_state("budget_token", token)

    return {"message": "Logged in successfully"}


@mcp.tool()
async def api_request(
    method: str,
    path: str,
    ctx: Context,
    query: dict[str, Any] | None = None,
    body: dict[str, Any] | None = None,
) -> Any:
    token = await ctx.get_state("budget_token")

    if not token:
        raise RuntimeError(
            "Login first with the login tool before calling protected routes"
        )

    if not path.startswith("/"):
        path = f"/{path}"

    async with httpx.AsyncClient(base_url=FASTAPI_BASE_URL) as client:
        response = await client.request(
            method.upper(),
            path,
            params=query,
            json=body,
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

    response.raise_for_status()

    if not response.content:
        return None

    try:
        return response.json()
    except ValueError:
        return response.text


@mcp.tool()
async def logout(ctx: Context) -> dict[str, str]:
    await ctx.delete_state("budget_token")
    return {"message": "Logged out of the MCP session"}


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host=MCP_HOST,
        port=MCP_PORT,
    )