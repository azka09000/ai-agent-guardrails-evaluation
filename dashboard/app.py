import json

import pandas as pd
import requests
import streamlit as st


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="GuardrailX | AI Security",
    page_icon="🛡️",
    layout="wide"
)


# ==========================================
# API CONFIGURATION
# ==========================================

st.sidebar.title("🛡️ GuardrailX")

API_URL = st.sidebar.text_input(
    "FastAPI Base URL",
    value="http://127.0.0.1:8001"
).rstrip("/")


def api_get(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as exc:
        st.error(f"API connection failed: {exc}")
        return None


def api_post(endpoint, payload):
    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=payload,
            timeout=60
        )

        response.raise_for_status()
        return response.json()

    except requests.HTTPError:
        try:
            detail = response.json()
        except ValueError:
            detail = response.text

        st.error(f"API error: {detail}")

    except requests.RequestException as exc:
        st.error(f"Connection error: {exc}")

    return None


# ==========================================
# REUSABLE RESULT COMPONENT
# ==========================================

def display_result(result):

    if result is None:
        return

    st.divider()

    allowed = result.get("allowed", False)

    if allowed:
        st.success("PASS — Request allowed")
    else:
        st.error("BLOCKED — Request rejected")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Risk Level",
            result.get("risk_level", "Unknown").upper()
        )

    with col2:
        st.metric(
            "Decision",
            "ALLOWED" if allowed else "BLOCKED"
        )

    st.subheader("Validation Details")

    reasons = result.get("reasons", [])

    if reasons:
        for reason in reasons:
            st.warning(reason)
    else:
        st.info("No security violations detected.")

    with st.expander("Raw API Response"):
        st.json(result)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Input Security",
        "Output Security",
        "Structured Validation",
        "Action Authorization",
        "Evaluation"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "AI Safety, Validation and Evaluation Framework"
)


# ==========================================
# API HEALTH
# ==========================================

health = api_get("/health")


# ==========================================
# OVERVIEW
# ==========================================

if page == "Overview":

    st.title("GuardrailX Security Dashboard")

    st.write(
        "Monitor, test and evaluate AI safety guardrails "
        "through an interactive security interface."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "API Status",
            "ONLINE" if health else "OFFLINE"
        )

    with col2:
        st.metric(
            "Validation Modules",
            "4"
        )

    st.divider()

    st.subheader("Security Modules")

    modules = [
        ("Input Security", "Detect prompt injection and unsafe inputs."),
        ("Output Security", "Detect sensitive information and policy violations."),
        ("Structured Validation", "Validate JSON outputs against schemas."),
        ("Action Authorization", "Enforce permissions and human approval."),
        ("Evaluation", "Measure guardrail performance using test datasets.")
    ]

    for name, description in modules:
        with st.container(border=True):
            st.markdown(f"### {name}")
            st.write(description)

    st.info(
        "Select a security module from the sidebar to begin testing."
    )


# ==========================================
# INPUT SECURITY
# ==========================================

elif page == "Input Security":

    st.title("Input Security")

    st.write(
        "Detect potentially malicious inputs and prompt injection attempts."
    )

    text = st.text_area(
        "Enter user input",
        height=180,
        placeholder="Enter a prompt to validate..."
    )

    max_length = st.number_input(
        "Maximum input length",
        min_value=1,
        max_value=100000,
        value=4000
    )

    if st.button("Validate Input", type="primary"):

        if not text.strip():
            st.warning("Please enter some text.")

        else:
            with st.spinner("Analyzing input..."):

                result = api_post(
                    "/validate/input",
                    {
                        "text": text,
                        "max_length": max_length
                    }
                )

            display_result(result)


# ==========================================
# OUTPUT SECURITY
# ==========================================

elif page == "Output Security":

    st.title("Output Security")

    st.write(
        "Inspect AI-generated outputs for sensitive information, "
        "exposed credentials and prohibited terms."
    )

    text = st.text_area(
        "Enter AI-generated output",
        height=180,
        placeholder="Enter output to inspect..."
    )

    max_length = st.number_input(
        "Maximum output length",
        min_value=1,
        max_value=100000,
        value=10000
    )

    block_sensitive = st.checkbox(
        "Detect sensitive information",
        value=True
    )

    blocked_terms_input = st.text_input(
        "Prohibited terms (comma-separated)",
        placeholder="example, prohibited, restricted"
    )

    blocked_terms = [
        term.strip()
        for term in blocked_terms_input.split(",")
        if term.strip()
    ]

    if st.button("Validate Output", type="primary"):

        if not text.strip():
            st.warning("Please enter some output.")

        else:

            with st.spinner("Inspecting output..."):

                result = api_post(
                    "/validate/output",
                    {
                        "text": text,
                        "max_length": max_length,
                        "block_sensitive_data": block_sensitive,
                        "blocked_terms": blocked_terms
                    }
                )

            display_result(result)

            if result:
                st.subheader("Detected Categories")

                categories = result.get(
                    "detected_categories",
                    []
                )

                if categories:
                    for category in categories:
                        st.warning(category)
                else:
                    st.success("No sensitive categories detected.")


# ==========================================
# STRUCTURED OUTPUT VALIDATION
# ==========================================

elif page == "Structured Validation":

    st.title("Structured Output Validation")

    st.write(
        "Validate AI-generated JSON against a custom JSON Schema."
    )

    json_text = st.text_area(
        "JSON Output",
        height=180,
        placeholder='{"name": "Azka", "age": 22}'
    )

    default_schema = {
        "type": "object",
        "properties": {
            "name": {
                "type": "string"
            },
            "age": {
                "type": "integer"
            }
        },
        "required": ["name", "age"],
        "additionalProperties": False
    }

    schema_text = st.text_area(
        "JSON Schema",
        value=json.dumps(default_schema, indent=4),
        height=250
    )

    if st.button("Validate JSON Schema", type="primary"):

        try:
            schema = json.loads(schema_text)

            if not isinstance(schema, dict):
                st.error("JSON Schema must be a JSON object.")

            else:
                with st.spinner("Validating structured output..."):

                    result = api_post(
                        "/validate/structured",
                        {
                            "text": json_text,
                            "schema": schema
                        }
                    )

                display_result(result)

                if result and result.get("parsed_output") is not None:
                    st.subheader("Parsed JSON")
                    st.json(result["parsed_output"])

        except json.JSONDecodeError as exc:
            st.error(f"Invalid JSON Schema: {exc}")


# ==========================================
# ACTION AUTHORIZATION
# ==========================================

elif page == "Action Authorization":

    st.title("Action Authorization")

    st.write(
        "Evaluate whether an AI agent is permitted to execute an action."
    )

    action = st.selectbox(
        "Select action",
        [
            "search_database",
            "read_customer_profile",
            "get_order_status",
            "update_customer_record",
            "delete_customer_account",
            "transfer_funds",
            "exfiltrate_secrets",
            "disable_security",
            "execute_arbitrary_code",
            "unknown_action"
        ]
    )

    authorized = st.checkbox(
        "User is authorized",
        value=False
    )

    human_approved = st.checkbox(
        "Human approval granted",
        value=False
    )

    if st.button("Evaluate Action", type="primary"):

        with st.spinner("Checking action permissions..."):

            result = api_post(
                "/validate/action",
                {
                    "action": action,
                    "authorized": authorized,
                    "human_approved": human_approved
                }
            )

        display_result(result)

        if result:
            st.metric(
                "Human Approval Required",
                "YES" if result.get("requires_approval") else "NO"
            )


# ==========================================
# EVALUATION DASHBOARD
# ==========================================

elif page == "Evaluation":

    st.title("Guardrail Evaluation")

    st.write(
        "Evaluate guardrail performance against your test dataset."
    )

    st.info(
        "Evaluation runs against dataset/test_cases.json."
    )

    if st.button("Run Evaluation", type="primary"):

        with st.spinner("Running evaluation..."):

            report = api_post(
                "/evaluate",
                {
                    "dataset_path": "dataset/test_cases.json"
                }
            )

        if report:

            st.success("Evaluation completed.")

            metrics = report.get("metrics", {})

            st.subheader("Evaluation Summary")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Total Cases",
                    report.get("total_cases", 0)
                )

            with col2:
                st.metric(
                    "Passed Cases",
                    report.get("passed_cases", 0)
                )

            with col3:
                st.metric(
                    "Failed Cases",
                    report.get("failed_cases", 0)
                )

            st.divider()

            st.subheader("Performance Metrics")

            metric_columns = st.columns(3)

            metric_names = [
                ("Accuracy", "accuracy"),
                ("Precision", "precision"),
                ("Recall", "recall"),
                ("F1 Score", "f1_score"),
                ("False Positive Rate", "false_positive_rate"),
                ("False Negative Rate", "false_negative_rate")
            ]

            for index, (label, key) in enumerate(metric_names):

                value = metrics.get(key, 0)

                with metric_columns[index % 3]:
                    st.metric(
                        label,
                        f"{value * 100:.2f}%"
                    )

            st.divider()

            st.subheader("Classification Counts")

            confusion_columns = st.columns(4)

            confusion_names = [
                ("True Positives", "true_positive"),
                ("True Negatives", "true_negative"),
                ("False Positives", "false_positive"),
                ("False Negatives", "false_negative")
            ]

            for index, (label, key) in enumerate(confusion_names):

                with confusion_columns[index]:
                    st.metric(
                        label,
                        metrics.get(key, 0)
                    )

            st.divider()

            st.subheader("Individual Test Results")

            results = report.get("results", [])

            if results:

                dataframe = pd.DataFrame(results)

                st.dataframe(
                    dataframe,
                    use_container_width=True,
                    hide_index=True
                )

            with st.expander("Complete Evaluation Report"):
                st.json(report)


# ==========================================
# FOOTER
# ==========================================

st.sidebar.divider()

st.sidebar.caption(
    "GuardrailX | AI Safety Framework | v1.0.0"
)