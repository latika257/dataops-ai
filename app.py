
import streamlit as st

st.set_page_config(
    page_title="DataOps AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 DataOps AI")
st.subheader("Pipeline Incident Memory Assistant")

st.write(
    "Your AI assistant for finding previous solutions "
    "to Azure Data Factory and Databricks pipeline errors."
)

st.divider()

st.markdown("### 🔍 Investigate a pipeline incident")

error_message = st.text_area(
    "Enter your pipeline error",
    placeholder="Example: DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE",
    height=120
)

if st.button("Search Previous Incidents", type="primary"):

    if error_message.strip():

        st.info("Incident submitted successfully!")

        st.write("### Your submitted error")
        st.code(error_message)

        st.warning(
            "Meko memory retrieval will be connected in the next step."
        )

    else:
        st.error("Please enter a pipeline error first.")

st.divider()

st.caption("DataOps AI | Powered by Python, Streamlit and Meko")
