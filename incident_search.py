
import asyncio
import json

from fastmcp import Client
from meko_client import create_meko_transport


async def get_text_response(result):
    """Extract text from a Meko MCP response."""

    if result.is_error:
        raise RuntimeError("Meko tool returned an error")

    if result.structured_content is not None:
        return result.structured_content

    for block in result.content:
        if hasattr(block, "text"):
            try:
                return json.loads(block.text)
            except json.JSONDecodeError:
                return block.text

    return None


async def main():

    transport = create_meko_transport()

    async with Client(transport) as client:

        # Create a conversation
        print("Creating conversation...")

        conversation_result = await client.call_tool(
            "conversation_create",
            {
                "agent_id": "dataops_ai",
                "title": "DataOps AI Incident Search"
            }
        )

        conversation_data = await get_text_response(
            conversation_result
        )

        conversation_id = conversation_data["id"]

        print("Conversation created.")

        # Find the datapack
        print("\nFinding datapack...")

        datapack_result = await client.call_tool(
            "datapack_search",
            {
                "conversation_id": conversation_id,
                "name": "meko_default_datapack",
                "limit": 10
            }
        )

        datapack_data = await get_text_response(datapack_result)

        if isinstance(datapack_data, str):
            datapack_data = json.loads(datapack_data)

        datapacks = datapack_data.get("datapacks", [])

        if not datapacks:
            raise RuntimeError("Default datapack not found")

        datapack = next(
            (
                item for item in datapacks
                if item.get("datapack_name") == "meko_default_datapack"
            ),
            datapacks[0]
        )

        datapack_id = datapack.get("id") or datapack.get("datapack_id")

        if not datapack_id:
            raise RuntimeError("Datapack ID not found")

        print("Datapack found.")

        # Search previous incident
        print("\nSearching previous Delta MERGE incident...")

        search_result = await client.call_tool(
            "context_search",
            {
                "query": (
                    "DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE. "
                    "Find the saved incident, root cause, verified resolution "
                    "and validation steps."
                ),
                "conversation_id": conversation_id,
                "agent_id": "dataops_ai",
                "datapack_id": datapack_id,
                "limit": 5,
                "force_source": "auto"
            }
        )

        search_data = await get_text_response(search_result)

        print("\n========== MEKO SEARCH RESULT ==========\n")
        print(search_data)


if __name__ == "__main__":
    asyncio.run(main())
