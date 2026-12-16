
import os
import asyncio

from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

# Load credentials from .env
load_dotenv()

MEKO_API_KEY = os.getenv("MEKO_API_KEY")
MEKO_MCP_URL = os.getenv("MEKO_MCP_URL")


def create_meko_transport():
    if not MEKO_API_KEY or not MEKO_MCP_URL:
        raise ValueError(
            "Meko API key or MCP URL is missing from .env"
        )

    return StreamableHttpTransport(
        url=MEKO_MCP_URL,
        headers={
            "Authorization": f"Bearer {MEKO_API_KEY}",
            "User-Agent": "dataops-ai/1.0"
        }
    )


async def test_connection():
    transport = create_meko_transport()

    print("Connecting to Meko...")

    async with Client(transport) as client:
        print("Connected successfully!")

        tools = await client.list_tools()

        print("\nAvailable Meko tools:")

        for tool in tools:
            print(f"- {tool.name}")


if __name__ == "__main__":
    asyncio.run(test_connection())
