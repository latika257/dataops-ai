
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


# --------------------------------------------------
# 1. Read Meko responses
# --------------------------------------------------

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


# --------------------------------------------------
# 2. Search previous incidents in Meko
# --------------------------------------------------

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

        search_data = await get_text_response(search_result)

        return search_data, conversation_id, datapack_id


# --------------------------------------------------
# 3. Extract previously verified learning
# --------------------------------------------------


def classify_incident(text):
    text = text.lower()

    if any(word in text for word in [
        "delta_merge",
        "multiple_source_row_matching_target_row",
        "delta merge",
        "merge error"
    ]):
        return "delta_merge"

    if any(word in text for word in [
        "sql server",
        "connection timeout",
        "connection timed out",
        "shir",
        "source connectivity"
    ]):
        return "sql_connectivity"

    if any(word in text for word in [
        "authentication",
        "unauthorized",
        "access denied",
        "permission denied",
        "401",
        "403"
    ]):
        return "authentication"

    return "unknown"


def get_verified_memory(data, current_error):

    retrieved = data.get("results", {})
    memory_items = retrieved.get("memory", [])

    current_type = classify_incident(current_error)

    for item in memory_items:

        memory_text = item.get("memory", "")

        if "Verified learning:" not in memory_text:
            continue

        # Extract the original incident from the saved memory
        incident_line = ""

        for line in memory_text.splitlines():
            if line.lower().startswith("incident:"):
                incident_line = line.split(":", 1)[1].strip()
                break

        if not incident_line:
            continue

        memory_type = classify_incident(incident_line)

        # Reject memories from a different incident category
        if current_type != "unknown":
            if memory_type != current_type:
                continue

        return memory_text

    return ""


def extract_section(memory_text, marker):

    if marker not in memory_text:
        return ""

    value = memory_text.split(marker, 1)[1]

    next_markers = [
        "Root cause:",
        "Resolution:",
        "Validation:"
    ]

    for next_marker in next_markers:

        if next_marker != marker and next_marker in value:
            value = value.split(next_marker, 1)[0]

    return value.strip().rstrip(".")


# --------------------------------------------------
# 4. Display previous incident report
# --------------------------------------------------

def show_incident_report(data, error_message):

    retrieved = data.get("results", {})

    knowledge_items = retrieved.get("knowledge_base", [])
    memory_items = retrieved.get("memory", [])

    st.success("Incident search completed!")

    st.markdown("## 📋 Incident Report")
    st.markdown(f"**Error:** `{error_message}`")

    verified_memory = get_verified_memory(data, error_message)

    if verified_memory:

        st.markdown("### 🧠 Previously Verified Learning")
        st.info("Retrieved from saved Meko memory.")

        sections = [
            ("Root Cause", "Root cause:"),
            ("Verified Resolution", "Resolution:"),
            ("Validation", "Validation:")
        ]

        for heading, marker in sections:

            value = extract_section(verified_memory, marker)

            if value:
                st.markdown(f"#### {heading}")
                st.write(value)

    else:

        st.warning(
            "No specifically labelled verified-learning memory "
            "was found for this incident."
        )

    st.divider()

    st.markdown("### 📚 Knowledge Base Evidence")

    if knowledge_items:

        for index, item in enumerate(knowledge_items, start=1):

            st.markdown(f"**Document excerpt {index}**")
            st.write(item.get("chunk_text", ""))

    else:

        st.info("No knowledge-base excerpts were returned.")

    st.divider()

    st.markdown("### 🔎 Retrieval Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Knowledge Base Results", len(knowledge_items))

    with col2:
        st.metric("Memory Results", len(memory_items))


# --------------------------------------------------
# 5. Save engineer-approved learning in Meko
# --------------------------------------------------

async def save_verified_learning(
    learning_text,
    conversation_id,
    datapack_id
):

    transport = create_meko_transport()

    async with Client(transport) as client:

        result = await client.call_tool(
            "memory_add",
            {
                "text": learning_text,
                "conversation_id": conversation_id,
                "agent_id": "dataops_ai",
                "datapack_id": datapack_id
            }
        )

        return await get_text_response(result)


# --------------------------------------------------
# 6. Streamlit application
# --------------------------------------------------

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


# Initialize session state

if "incident_data" not in st.session_state:
    st.session_state.incident_data = None

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "datapack_id" not in st.session_state:
    st.session_state.datapack_id = None

if "saved" not in st.session_state:
    st.session_state.saved = False


# Search button

if st.button("Search Previous Incidents", type="primary"):

    if not error_message.strip():

        st.error("Please enter a pipeline error.")

    else:

        try:

            with st.spinner("Searching Meko memory..."):

                result, conversation_id, datapack_id = asyncio.run(
                    search_meko_incident(error_message.strip())
                )

            st.session_state.incident_data = result
            st.session_state.conversation_id = conversation_id
            st.session_state.datapack_id = datapack_id
            st.session_state.error_message = error_message.strip()
            st.session_state.saved = False

            st.success("Search completed successfully!")

        except Exception as error:

            st.error("Unable to retrieve incident details.")
            st.code(str(error))


# Display retrieved incident

if st.session_state.incident_data is not None:

    data = st.session_state.incident_data
    current_error = st.session_state.error_message

    show_incident_report(data, current_error)

    st.divider()

    # Engineer approval section

    st.markdown("## 🧑‍💻 Engineer Verification")

    st.write(
        "Review the incident and enter the resolution "
        "you have investigated and verified."
    )

    previous_memory = get_verified_memory(data, current_error)

    default_root_cause = extract_section(
        previous_memory,
        "Root cause:"
    )

    default_resolution = extract_section(
        previous_memory,
        "Resolution:"
    )

    default_validation = extract_section(
        previous_memory,
        "Validation:"
    )

    with st.form("verified_learning_form"):

        root_cause = st.text_area(
            "Verified Root Cause",
            value=default_root_cause,
            placeholder="Enter the confirmed root cause..."
        )

        resolution = st.text_area(
            "Verified Resolution",
            value=default_resolution,
            placeholder="Enter the fix that was successfully tested..."
        )

        validation = st.text_area(
            "Validation Steps",
            value=default_validation,
            placeholder="Enter how you confirmed the fix worked..."
        )

        approved = st.checkbox(
            "I have reviewed and verified this resolution."
        )

        save_button = st.form_submit_button(
            "Approve & Save Verified Learning",
            type="primary"
        )

    if save_button:

        if not root_cause.strip():
            st.error("Please enter the verified root cause.")

        elif not resolution.strip():
            st.error("Please enter the verified resolution.")

        elif not validation.strip():
            st.error("Please enter the validation steps.")

        elif not approved:
            st.warning(
                "Please confirm that the resolution has been verified."
            )

        else:

            learning_text = (
                f"Verified learning:\n"
                f"Incident: {current_error}\n"
                f"Root cause: {root_cause.strip()}\n"
                f"Resolution: {resolution.strip()}\n"
                f"Validation: {validation.strip()}"
            )

            try:

                with st.spinner("Saving verified learning in Meko..."):

                    save_result = asyncio.run(
                        save_verified_learning(
                            learning_text,
                            st.session_state.conversation_id,
                            st.session_state.datapack_id
                        )
                    )

                st.session_state.saved = True

                st.success(
                    "Verified learning successfully saved in Meko!"
                )

                st.markdown("### Saved Learning")
                st.write(learning_text)

            except Exception as error:

                st.error("Unable to save verified learning.")
                st.code(str(error))

    if st.session_state.saved:

        st.success(
            "This incident's verified learning has been saved."
        )


st.divider()

st.caption(
    "DataOps AI | Powered by Python, Streamlit and Meko"
)
