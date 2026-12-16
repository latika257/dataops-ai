
import asyncio
import json

from meko_client import create_meko_transport
from fastmcp import Client


async def main():

    transport = create_meko_transport()

    async with Client(transport) as client:

        print("Creating DataOps AI conversation...")

        result = await client.call_tool(
            "conversation_create",
            {
                "agent_id": "dataops_ai",
                "title": "DataOps AI Incident Investigation"
            }
        )

        if result.is_error:
            raise RuntimeError("Meko conversation creation failed")

        # Read the JSON response from the first text block
        response_text = result.content[0].text

        conversation_data = json.loads(response_text)

        conversation_id = conversation_data["id"]

        print("Conversation created successfully!")

        print("Conversation ID captured successfully.")

        print("\nSearching for default datapack...")

        datapack_result = await client.call_tool(
            "datapack_search",
            {
                "conversation_id": conversation_id,
                "name": "meko_default_datapack",
                "limit": 10
            }
        )

        if datapack_result.is_error:
            raise RuntimeError("Datapack search failed")

        print("\nDatapack search completed.")

        if datapack_result.structured_content is not None:
            print(datapack_result.structured_content)
        else:
            for block in datapack_result.content:
                if hasattr(block, "text"):
                    print(block.text)


if __name__ == "__main__":
    asyncio.run(main())
