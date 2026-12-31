import sys
from pathlib import Path
from datetime import datetime

import streamlit as st


# --------------------------------------------------
# Project imports
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from azure_classifier import classify_ticket, ClassificationError
from src.fm_assistant import generate_support_response, SAFE_FALLBACK


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="IT Support AI | Ticket Assistant",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# Session state
# --------------------------------------------------

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "ticket_text" not in st.session_state:
    st.session_state.ticket_text = ""


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.title("🎫 IT Support AI")

    st.caption("AI-Assisted Ticket Management")

    st.divider()

    st.subheader("System Components")

    st.markdown(
        """
        **Azure Machine Learning**

        Six-category ticket classification

        **Google Gemini**

        Draft support response generation

        **Safety Controls**

        Input validation, PII redaction,
        output validation and fallback handling
        """
    )

    st.divider()

    st.subheader("Supported Categories")

    categories = [
        "O365",
        "Computer-Services",
        "Software",
        "Fileservice",
        "Active Directory",
        "Support general",
    ]

    for category_name in categories:
        st.write("•", category_name)

    st.divider()

    st.caption(
        "Development prototype | Synthetic tickets only"
    )


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("AI-Assisted IT Support")

st.markdown(
    "### Intelligent Ticket Classification & Support Response"
)

st.write(
    "Submit an IT support issue to classify it using "
    "Azure Machine Learning and generate a draft "
    "support response using Gemini."
)

st.info(
    "🔒 Use synthetic tickets only. "
    "Do not enter passwords, verification codes, "
    "or personal information."
)


# --------------------------------------------------
# Main layout
# --------------------------------------------------

left_column, right_column = st.columns(
    [1.15, 1],
    gap="large",
)


# --------------------------------------------------
# Ticket submission
# --------------------------------------------------

with left_column:

    with st.container(border=True):

        st.subheader("📝 Submit a Support Ticket")

        st.caption(
            "Describe the technical problem clearly. "
            "The AI will classify the issue and prepare "
            "a draft response."
        )

        with st.form("ticket_form"):

            ticket = st.text_area(
                "Ticket Description",
                placeholder=(
                    "Example: Microsoft Outlook is not "
                    "opening on my laptop."
                ),
                height=200,
                max_chars=5000,
                help="Maximum 5000 characters.",
            )

            st.caption(
                f"{len(ticket)} / 5000 characters"
            )

            submitted = st.form_submit_button(
                "Analyze Ticket",
                type="primary",
                use_container_width=True,
            )


    # ----------------------------------------------
    # Process submitted ticket
    # ----------------------------------------------

    if submitted:

        st.session_state.analysis_result = None

        if not ticket.strip():

            st.error(
                "Please enter a ticket description."
            )

        else:

            st.session_state.ticket_text = ticket

            with st.status(
                "Analyzing your support ticket...",
                expanded=True,
            ) as status:

                st.write(
                    "Step 1: Sending ticket to Azure ML..."
                )

                try:

                    category = classify_ticket(ticket)

                except ClassificationError as exc:

                    st.session_state.analysis_result = {
                        "status": "classification_failed",
                        "ticket": ticket,
                        "error": str(exc),
                    }

                    status.update(
                        label="Classification unavailable",
                        state="error",
                        expanded=True,
                    )

                else:

                    st.write(
                        "Azure ML classification completed."
                    )

                    st.write(
                        f"Predicted category: {category}"
                    )

                    st.write(
                        "Step 2: Generating Gemini response..."
                    )

                    response = generate_support_response(
                        ticket,
                        category,
                    )

                    if response == SAFE_FALLBACK:

                        st.session_state.analysis_result = {
                            "status": "generation_failed",
                            "ticket": ticket,
                            "category": category,
                            "response": SAFE_FALLBACK,
                        }

                        status.update(
                            label="Classification complete; "
                                  "support draft unavailable",
                            state="error",
                            expanded=False,
                        )

                    else:

                        st.session_state.analysis_result = {
                            "status": "success",
                            "ticket": ticket,
                            "category": category,
                            "response": response,
                            "timestamp": datetime.now().strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                        }

                        status.update(
                            label="Ticket analysis completed",
                            state="complete",
                            expanded=False,
                        )


# --------------------------------------------------
# Results panel
# --------------------------------------------------

with right_column:

    st.subheader("📊 Ticket Analysis")

    result = st.session_state.analysis_result

    if result is None:

        with st.container(border=True):

            st.info(
                "Your ticket analysis will appear here "
                "after you submit a ticket."
            )

            st.markdown(
                """
                **Analysis workflow**

                1. Validate the ticket description
                2. Classify the ticket using Azure ML
                3. Generate a support response using Gemini
                4. Validate and display the draft
                """
            )

    elif result["status"] == "classification_failed":

        with st.container(border=True):

            st.error("Classification unavailable")

            st.write(result["error"])

            st.warning(
                "No category was generated. "
                "This ticket requires manual IT support review."
            )

    else:

        # ------------------------------------------
        # Classification result
        # ------------------------------------------

        with st.container(border=True):

            st.success("Ticket classified successfully")

            st.caption("Predicted Ticket Category")

            st.markdown(
                f"### {result['category']}"
            )

            st.caption(
                "Classification provided by Azure Machine Learning"
            )

        # ------------------------------------------
        # Support response
        # ------------------------------------------

        st.subheader("🤖 AI Support Response")

        with st.container(border=True):

            if result["status"] == "generation_failed":

                st.warning(
                    "Gemini could not produce a valid "
                    "support response."
                )

                st.write(SAFE_FALLBACK)

            else:

                st.success(
                    "Support response generated successfully"
                )

                st.caption(
                    "Draft response prepared using Gemini"
                )

                st.divider()

                # Display the complete returned response.
                st.markdown(result["response"])

                st.divider()

                st.caption(
                    f"Generated: {result['timestamp']}"
                )

                st.download_button(
                    label="Download Support Response",
                    data=result["response"],
                    file_name="it_support_response.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

                st.code(
                    result["response"],
                    language=None,
                )

        st.caption(
            "AI-generated draft for IT support review. "
            "The response is not an automatically "
            "approved resolution."
        )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "AI-Assisted IT Support Ticket Management | "
    "Azure Machine Learning + Google Gemini | "
    "Development Prototype"
)