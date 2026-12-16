
import streamlit as st
import asyncio
import json

from fastmcp import Client
from meko_client import create_meko_transport

st.set_page_config(
    page_title="DataOps AI",
    page_icon="🤖",
    layout="wide"
)


async def get_text_response(result):
    if result.is_error:
        raise RuntimeError("Meko returned an error")

    if result.structured_content is not None:
        return result.structured_content

    for block in result.content:
        if hasattr(block, "text"):
            try:
                return json.loads(block.text)
            except json.JSONDecodeError:
                return block.text

    return None


async def search_meko_incident(error_message):
    transport = create_meko_transport()

    async with Client(transport) as client:

        conversation_result = await client.call_tool(
            "conversation_create",
            {
                "agent_id": "dataops_ai",
                "title": "DataOps AI Incident Investigation"
            }
        )

        conversation_data = await get_text_response(
            conversation_result
        )
        conversation_id = conversation_data["id"]

        datapack_result = await client.call_tool(
            "datapack_search",
            {
                "conversation_id": conversation_id,
                "name": "meko_default_datapack",
                "limit": 10
            }
        )

        datapack_data = await get_text_response(datapack_result)
        datapacks = datapack_data.get("datapacks", [])

        if not datapacks:
            raise RuntimeError("Meko datapack not found")

        datapack = next(
            (
                item for item in datapacks
                if item.get("datapack_name") == "meko_default_datapack"
            ),
            datapacks[0]
        )

        datapack_id = (
            datapack.get("id") or datapack.get("datapack_id")
        )

        if not datapack_id:
            raise RuntimeError("Datapack ID not found")

        search_result = await client.call_tool(
            "context_search",
            {
                "query": (
                    f"Find previous incidents related to this error: "
                    f"{error_message}. Return the incident, root cause, "
                    f"verified resolution and validation steps."
                ),
                "conversation_id": conversation_id,
                "agent_id": "dataops_ai",
                "datapack_id": datapack_id,
                "limit": 5,
                "force_source": "auto"
            }
        )

        return await get_text_response(search_result)


def show_incident_report(data, error_message):

    # Meko returns the retrieved information inside "results"
    retrieved = data.get("results", {})

    knowledge_items = retrieved.get("knowledge_base", [])
    memory_items = retrieved.get("memory", [])

    st.success("Previous incident information found!")

    st.markdown("## 📋 Incident Report")
    st.markdown(f"**Error:** `{error_message}`")

    # Find the previously verified learning memory
    verified_memory = next(
        (
            item.get("memory", "")
            for item in memory_items
            if "Verified learning:" in item.get("memory", "")
        ),
        ""
    )

    if verified_memory:
        st.markdown("### 🧠 Previously Verified Learning")
        st.info("This information was retrieved from saved Meko memory.")

        sections = [
            ("Root Cause", "Root cause:"),
            ("Verified Resolution", "Resolution:"),
            ("Validation", "Validation:")
        ]

        for heading, marker in sections:
            if marker in verified_memory:
                value = verified_memory.split(marker, 1)[1]

                # Stop at the next section, if present
                next_markers = [
                    "Root cause:",
                    "Resolution:",
                    "Validation:"
                ]

                for next_marker in next_markers:
                    if next_marker != marker and next_marker in value:
                        value = value.split(next_marker, 1)[0]

                st.markdown(f"#### {heading}")
                st.write(value.strip().rstrip("."))

    else:
        st.warning(
            "No specifically labelled verified-learning memory "
            "was found for this search."
        )

    # Display evidence from the uploaded knowledge document
    st.markdown("---")
    st.markdown("### 📚 Knowledge Base Evidence")

    if knowledge_items:
        for index, item in enumerate(knowledge_items, start=1):
            chunk = item.get("chunk_text", "")
            st.markdown(f"**Document excerpt {index}**")
            st.write(chunk)

    else:
        st.info("No knowledge-base excerpts were returned.")

    # Show how many results came from each source
    st.markdown("---")
    st.markdown("### 🔎 Retrieval Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Knowledge Base Results", len(knowledge_items))

    with col2:
        st.metric("Memory Results", len(memory_items))


st.title("🤖 DataOps AI")
st.subheader("Pipeline Incident Memory Assistant")

st.write(
    "Find previously solved Azure Data Factory and "
    "Databricks pipeline incidents using Meko memory."
)

st.divider()

st.markdown("### 🔍 Investigate a Pipeline Incident")

error_message = st.text_area(
    "Enter your pipeline error",
    placeholder=(
        "Example: "
        "DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE"
    ),
    height=100
)

if st.button("Search Previous Incidents", type="primary"):

    if not error_message.strip():
        st.error("Please enter a pipeline error.")

    else:
        try:
            with st.spinner("Searching Meko memory..."):
                result = asyncio.run(
                    search_meko_incident(error_message.strip())
                )

            if isinstance(result, dict):
                show_incident_report(
                    result,
                    error_message.strip()
                )
            else:
                st.error("Meko returned an unexpected response format.")
                st.write(result)

        except Exception as error:
            st.error("Unable to retrieve incident details.")
            st.code(str(error))

st.divider()

st.caption("DataOps AI | Powered by Python, Streamlit and Meko")
