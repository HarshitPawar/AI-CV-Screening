
import pandas as pd
import streamlit as st

from services.dashboard_service import (
    get_dashboard_metrics,
    filter_screening_records
)


def render_dashboard(records: list):
    st.title("Recruiter Dashboard")
    st.caption("AI-powered candidate screening overview")

    if not records:
        st.info(
            "No screening records found. "
            "Upload CVs and complete candidate screening first."
        )
        return

    metrics = get_dashboard_metrics(records)

    # -------------------------
    # Dashboard metrics
    # -------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Candidates", metrics["total"])
    col2.metric("Shortlisted", metrics["shortlisted"])
    col3.metric("Rejected", metrics["rejected"])

    col4, col5 = st.columns(2)

    col4.metric("Manual Review", metrics["manual_review"])
    col5.metric("Average Match Score", f'{metrics["average_score"]}%')

    st.divider()

    # -------------------------
    # Decision distribution
    # -------------------------

    st.subheader("Screening Distribution")

    distribution = pd.DataFrame({
        "Decision": ["Shortlisted", "Rejected", "Manual Review"],
        "Candidates": [
            metrics["shortlisted"],
            metrics["rejected"],
            metrics["manual_review"]
        ]
    })

    st.bar_chart(
        distribution.set_index("Decision")
    )

    st.divider()

    # -------------------------
    # Search and filters
    # -------------------------

    st.subheader("Candidate Records")

    search_query = st.text_input(
        "Search by candidate name, email or job title"
    )

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        selected_decision = st.selectbox(
            "Filter by decision",
            ["All", "Shortlisted", "Rejected", "Manual Review"]
        )

    with filter_col2:
        score_range = st.slider(
            "Match score range",
            min_value=0,
            max_value=100,
            value=(0, 100)
        )

    filtered_records = filter_screening_records(
        records=records,
        search_query=search_query,
        decision=selected_decision,
        min_score=score_range[0],
        max_score=score_range[1]
    )

    st.caption(f"Showing {len(filtered_records)} candidates")

    # -------------------------
    # Candidate table
    # -------------------------

    table_data = []

    for record in filtered_records:
        table_data.append({
            "Candidate": record.get("candidate_name"),
            "Email": record.get("candidate_email"),
            "Job": record.get("job_title"),
            "Match Score": record.get("match_score"),
            "Decision": record.get("decision"),
            "Recruiter Email": record.get(
                "recruiter_notification_status"
            ),
            "Candidate Email": record.get(
                "candidate_notification_status"
            )
        })

    st.dataframe(
        pd.DataFrame(table_data),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # -------------------------
    # Candidate detailed view
    # -------------------------

    st.subheader("Candidate Details")

    for index, record in enumerate(filtered_records):
        candidate_name = (
            record.get("candidate_name") or "Unknown Candidate"
        )

        score = float(record.get("match_score") or 0)
        decision = record.get("decision") or "Manual Review"

        with st.expander(
            f"{candidate_name} | {score}% | {decision}"
        ):
            st.write("**Email:**", record.get("candidate_email"))
            st.write("**Phone:**", record.get("candidate_phone"))
            st.write("**Job:**", record.get("job_title"))
            st.write("**Match Score:**", f"{score}%")
            st.write("**Decision:**", decision)

            st.write("**Explanation:**")
            st.write(record.get("explanation") or "Not available")

            st.write("**Decision Reasons:**")
            st.write(record.get("decision_reasons") or [])

            st.write("**Review Flags:**")
            st.write(record.get("review_flags") or [])

            st.write("**Matched Required Skills:**")
            st.write(record.get("matched_required_skills") or [])

            st.write("**Missing Required Skills:**")
            st.write(record.get("missing_required_skills") or [])

            st.write(
                "**Recruiter Notification:**",
                record.get("recruiter_notification_status")
            )

            st.write(
                "**Candidate Notification:**",
                record.get("candidate_notification_status")
            )

    # -------------------------
    # CSV export
    # -------------------------

    st.divider()
    st.subheader("Export Screening Report")

    export_df = pd.DataFrame(table_data)

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Candidate Report (CSV)",
        data=csv_data,
        file_name="candidate_screening_report.csv",
        mime="text/csv"
    )
