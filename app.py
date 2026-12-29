
import json
import streamlit as st
from services.email.notification_service import (
    notify_recruiter,
    notify_candidate
)

from frontend.dashboard import render_dashboard
from database.repository import get_all_screening_results

from database.connection import init_db

from database.repository import (
    save_job,
    save_candidate,
    save_screening_result,
    get_all_screening_results
)

from config import settings

from services.document_processing.document_service import (
    process_multiple_documents
)

from services.extraction.candidate_extractor import (
    extract_candidates_batch
)

from services.matching.jd_analyzer import (
    analyze_job_description
)

from services.matching.matching_engine import (
    match_candidate_to_job,
    generate_match_explanation
)

from services.decisions.decision_engine import (
    evaluate_candidate
)


# --------------------------------------------------
# STREAMLIT CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title=settings.PROJECT_NAME,
    page_icon="📄",
    layout="wide"
)

st.sidebar.title("Navigation")

selected_page = st.sidebar.radio(
    "Go to",
    ["CV Screening", "Recruiter Dashboard"]
)

if selected_page == "Recruiter Dashboard":
    records = get_all_screening_results()
    render_dashboard(records)
    st.stop()

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def clear_candidate_data():
    """Clear candidate and matching results."""
    st.session_state.pop("candidate_results", None)
    st.session_state.pop("matching_results", None)


def clear_matching_data():
    """Clear previous matching results."""
    st.session_state.pop("matching_results", None)


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

def main():
        # Initialize database tables.
    try:
        init_db()
    except Exception as error:
        st.error(f"Database initialization failed: {error}")
        st.stop()

    st.title("AI-Based CV Screening System")

    st.write(
        "Upload candidate resumes, analyze job descriptions, "
        "and evaluate candidate relevance using AI."
    )

    # ==================================================
    # PHASE 2: CV UPLOAD AND DOCUMENT PROCESSING
    # ==================================================

    st.divider()
    st.header("1. Upload Candidate CVs")

    uploaded_files = st.file_uploader(
        "Upload PDF, JPG or PNG files",
        type=["pdf", "jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if uploaded_files:

        st.info(
            f"{len(uploaded_files)} CV(s) uploaded."
        )

        if st.button(
            "Extract CV Text",
            type="primary"
        ):

            # Validate uploaded file sizes.

            max_size = (
                settings.MAX_FILE_SIZE_MB * 1024 * 1024
            )

            oversized_files = [
                file.name
                for file in uploaded_files
                if file.size > max_size
            ]

            if oversized_files:

                st.error(
                    "These files exceed the upload limit: "
                    + ", ".join(oversized_files)
                )

            else:

                with st.spinner(
                    "Processing uploaded CVs..."
                ):

                    results = process_multiple_documents(
                        uploaded_files
                    )

                    st.session_state["cv_results"] = results

                    # New CVs invalidate previous results.
                    clear_candidate_data()

                st.success(
                    "Document processing completed!"
                )

    # Display document processing results.

    document_results = st.session_state.get(
        "cv_results",
        []
    )

    if document_results:

        st.subheader("Document Processing Results")

        successful = sum(
            item["status"] == "success"
            for item in document_results
        )

        failed = sum(
            item["status"] == "failed"
            for item in document_results
        )

        empty = sum(
            item["status"] == "empty"
            for item in document_results
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total CVs",
            len(document_results)
        )

        col2.metric(
            "Successfully Processed",
            successful
        )

        col3.metric(
            "Failed / Empty",
            failed + empty
        )

        for index, result in enumerate(document_results):

            with st.expander(
                f"Document: {result['filename']}"
            ):

                st.write(
                    "**Status:**",
                    result["status"]
                )

                st.write(
                    "**Extraction Method:**",
                    result["extraction_method"]
                )

                st.write(
                    "**Total Pages:**",
                    result["total_pages"]
                )

                st.write(
                    "**Direct Extraction Pages:**",
                    result["direct_pages"]
                )

                st.write(
                    "**OCR Pages:**",
                    result["ocr_pages"]
                )

                if result["status"] == "failed":

                    st.error(
                        result.get("error", "Processing failed.")
                    )

                elif result["status"] == "empty":

                    st.warning(
                        "No readable text found. "
                        "Manual review is required."
                    )

                else:

                    st.text_area(
                        "Extracted CV Text",
                        value=result["text"],
                        height=250,
                        key=f"cv_text_{index}"
                    )

    # ==================================================
    # PHASE 3: CANDIDATE INFORMATION EXTRACTION
    # ==================================================

    st.divider()
    st.header("2. AI-Based Candidate Information Extraction")

    if document_results:

        if st.button(
            "Extract Candidate Information",
            type="primary"
        ):

            with st.spinner(
                "Gemini is analyzing candidate CVs..."
            ):

                candidate_results = extract_candidates_batch(
                    document_results
                )

                # Save successfully extracted candidates to SQLite.
                for item in candidate_results:

                    if item.get("status") != "success":
                        continue

                    profile = item.get("profile", {})

                    # Find the corresponding document processing result.
                    document = next(
                        (
                            doc for doc in document_results
                            if doc.get("filename") == item.get("filename")
                        ),
                        {}
                    )

                    try:

                        candidate_id = save_candidate(
                            profile,
                            document
                        )

                        # Keep the database ID for Phase 5 result saving.
                        item["database_candidate_id"] = candidate_id

                    except Exception as error:

                        item["database_save_error"] = str(error)

                st.session_state["candidate_results"] = candidate_results

                # New extraction invalidates old matching.
                clear_matching_data()

            st.success(
                "Candidate information extraction completed!"
            )

    # Display structured candidate profiles.

    candidate_results = st.session_state.get(
        "candidate_results",
        []
    )

    if candidate_results:

        st.subheader("Extracted Candidate Profiles")

        successful = sum(
            item.get("status") == "success"
            for item in candidate_results
        )

        failed = sum(
            item.get("status") == "failed"
            for item in candidate_results
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Profiles Extracted",
            successful
        )

        col2.metric(
            "Extraction Failed",
            failed
        )

        for index, candidate in enumerate(candidate_results):

            with st.expander(
                candidate.get("filename", f"Candidate {index + 1}")
            ):

                if candidate.get("status") != "success":

                    st.error(
                        candidate.get(
                            "error",
                            "Candidate extraction failed."
                        )
                    )

                    continue

                profile = candidate.get("profile", {})

                st.write(
                    "**Name:**",
                    profile.get("full_name") or "Not found"
                )

                st.write(
                    "**Email:**",
                    profile.get("email") or "Not found"
                )

                st.write(
                    "**Phone:**",
                    profile.get("phone") or "Not found"
                )

                st.write(
                    "**Skills:**",
                    ", ".join(profile.get("skills", []))
                    or "Not found"
                )

                st.write(
                    "**Total Experience:**",
                    profile.get("total_experience_years")
                    if profile.get("total_experience_years") is not None
                    else "Not established"
                )

                st.write("**Education:**")
                st.json(profile.get("education", []))

                st.write("**Work Experience:**")
                st.json(profile.get("experience", []))

                st.write("**Projects:**")
                st.json(profile.get("projects", []))

                missing_fields = profile.get(
                    "missing_fields",
                    []
                )

                if missing_fields:

                    st.warning(
                        "Missing fields: "
                        + ", ".join(missing_fields)
                    )

                st.write("**Extraction Notes:**")

                st.write(
                    profile.get("extraction_notes", [])
                )

                st.download_button(
                    label="Download Candidate JSON",
                    data=json.dumps(
                        profile,
                        indent=4,
                        ensure_ascii=False
                    ),
                    file_name=f"candidate_{index + 1}.json",
                    mime="application/json",
                    key=f"download_candidate_{index}"
                )

    # ==================================================
    # PHASE 4: JOB DESCRIPTION ANALYSIS
    # ==================================================

    st.divider()
    st.header("3. Job Description Analysis")

    jd_text = st.text_area(
        "Enter Job Description",
        height=250,
        placeholder="Paste the complete job description here...",
        key="jd_text"
    )

    if st.button(
        "Analyze Job Description",
        type="primary"
    ):

        if not jd_text.strip():

            st.warning(
                "Please enter a job description."
            )

        else:

            try:

                with st.spinner(
                    "Gemini is analyzing the job description..."
                ):

                    job_profile = analyze_job_description(
                        jd_text
                    )

                    st.session_state["job_profile"] = (
                        job_profile.model_dump()
                    )
                    job_id = save_job(
                        jd_text,
                        job_profile.model_dump()
                    )

                    st.session_state["job_id"] = job_id

                    # New JD invalidates old matching scores.
                    clear_matching_data()

                st.success(
                    "Job description analyzed successfully!"
                )

            except Exception as error:

                st.error(
                    f"JD analysis failed: {error}"
                )

    # Display extracted job requirements.

    job_profile = st.session_state.get(
        "job_profile"
    )

    if job_profile:

        st.subheader("Extracted Job Requirements")

        st.json(job_profile)

    # ==================================================
    # PHASE 4 + 5: MATCHING AND DECISION ENGINE
    # ==================================================

    st.divider()
    st.header("4. Candidate Matching & Screening Decisions")

    if candidate_results and job_profile:

        if st.button(
            "Match Candidates Against JD",
            type="primary"
        ):

            matching_results = []

            with st.spinner(
                "Matching candidates and evaluating screening decisions..."
            ):

                for item in candidate_results:

                    if item.get("status") != "success":
                        continue

                    candidate_profile = item.get("profile")

                    if not candidate_profile:
                        continue

                    try:

                        # Phase 4: Candidate matching.

                        result = match_candidate_to_job(
                            candidate_profile,
                            job_profile
                        )

                        result["filename"] = item.get(
                            "filename",
                            "Unknown candidate"
                        )

                        result["explanation"] = (
                            generate_match_explanation(result)
                        )

                        # Phase 5: Decision engine.

                        decision_result = evaluate_candidate(
                            candidate_profile,
                            result,
                            job_profile
                        )

                        result["decision"] = (
                            decision_result["decision"]
                        )

                        result["decision_reasons"] = (
                            decision_result["reasons"]
                        )

                        result["review_flags"] = (
                            decision_result["review_flags"]
                        )
                        # Get candidate database ID.
                        candidate_id = item.get("database_candidate_id")

                        # Fallback for profiles already in session state.
                        if not candidate_id:

                            document = next(
                                (
                                    doc for doc in document_results
                                    if doc.get("filename") == item.get("filename")
                                ),
                                {}
                            )

                            candidate_id = save_candidate(
                                candidate_profile,
                                document
                            )

                            item["database_candidate_id"] = candidate_id

                        # Save screening result.
                        job_id = st.session_state["job_id"]

                        screening_id = save_screening_result(
                            job_id,
                            candidate_id,
                            result
                        )

                        result["database_screening_id"] = screening_id

                        matching_results.append(result)

                    except Exception as error:

                        matching_results.append({
                            "filename": item.get(
                                "filename",
                                "Unknown candidate"
                            ),
                            "status": "failed",
                            "error": str(error)
                        })

                st.session_state["matching_results"] = (
                    matching_results
                )

            st.success(
                f"Screening completed for "
                f"{len(matching_results)} candidate(s)."
            )

    elif not candidate_results:

        st.info(
            "Please upload CVs and extract candidate information first."
        )

    elif not job_profile:

        st.info(
            "Please analyze a job description before matching candidates."
        )

    # ==================================================
    # DISPLAY FINAL SCREENING RESULTS
    # ==================================================

    matching_results = st.session_state.get(
        "matching_results",
        []
    )

    if matching_results:

        st.divider()
        st.header("5. Final Candidate Screening Results")

        valid_results = [
            result for result in matching_results
            if result.get("status") != "failed"
        ]

        failed_results = [
            result for result in matching_results
            if result.get("status") == "failed"
        ]

        # Decision counts.

        shortlisted = sum(
            result.get("decision") == "Shortlisted"
            for result in valid_results
        )

        rejected = sum(
            result.get("decision") == "Rejected"
            for result in valid_results
        )

        manual_review = sum(
            result.get("decision") == "Manual Review"
            for result in valid_results
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Evaluated",
            len(valid_results)
        )

        col2.metric(
            "Shortlisted",
            shortlisted
        )

        col3.metric(
            "Rejected",
            rejected
        )

        col4.metric(
            "Manual Review",
            manual_review
        )

        # Display each candidate's result.

        for index, result in enumerate(matching_results):

            with st.expander(
                f"{result['filename']} "
                f"| "
                f"{'Processing Failed' if result.get('status') == 'failed' else str(result['match_score']) + '%'}"
            ):

                if result.get("status") == "failed":

                    st.error(
                        result.get("error", "Matching failed.")
                    )

                    continue

                st.metric(
                    "Overall Match Score",
                    f"{result['match_score']}%"
                )

                decision = result.get("decision")

                if decision == "Shortlisted":

                    st.success(
                        f"Decision: {decision}"
                    )

                elif decision == "Rejected":

                    st.error(
                        f"Decision: {decision}"
                    )

                else:

                    st.warning(
                        f"Decision: {decision}"
                    )

                st.write("**Matched Required Skills:**")

                st.write(
                    result.get("matched_required_skills", [])
                )

                st.write("**Missing Required Skills:**")

                st.write(
                    result.get("missing_required_skills", [])
                )

                st.write("**Matched Preferred Skills:**")

                st.write(
                    result.get("matched_preferred_skills", [])
                )

                st.write("**Score Breakdown:**")

                score_col1, score_col2 = st.columns(2)

                score_col1.metric(
                    "Required Skills",
                    f"{result.get('required_skill_score', 0)}%"
                )

                score_col2.metric(
                    "Preferred Skills",
                    f"{result.get('preferred_skill_score', 0)}%"
                )

                score_col3, score_col4, score_col5 = st.columns(3)

                score_col3.metric(
                    "Experience",
                    f"{result.get('experience_score', 0)}%"
                )

                score_col4.metric(
                    "Education",
                    f"{result.get('education_score', 0)}%"
                )

                score_col5.metric(
                    "Projects",
                    f"{result.get('project_score', 0)}%"
                )

                st.write("**Matching Explanation:**")

                st.write(
                    result.get("explanation", "")
                )

                st.write("**Decision Reasons:**")

                for reason in result.get(
                    "decision_reasons",
                    []
                ):

                    st.write(f"- {reason}")

                review_flags = result.get(
                    "review_flags",
                    []
                )

                if review_flags:

                    st.warning(
                        "Recruiter verification required."
                    )

                    for flag in review_flags:

                        st.write(f"- {flag}")

        if failed_results:

            st.warning(
                f"{len(failed_results)} candidate(s) "
                "could not be evaluated."
            )
        
    # ==========================================
    # PHASE 6: DATABASE HISTORY
    # ==========================================

    st.divider()
    st.header("6. Saved Screening History")

    if st.button("Refresh Database Records"):

        try:

            history = get_all_screening_results()

            st.session_state["database_history"] = history

        except Exception as error:

            st.error(
                f"Unable to retrieve database records: {error}"
            )

    history = st.session_state.get(
        "database_history",
        []
    )

    if history:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"{len(history)} screening record(s) retrieved from SQLite."
        )

    else:

        st.info(
            "No screening records found. "
            "Process CVs and match candidates to a job first."
        )



    # ==========================================
    # PHASE 7: EMAIL NOTIFICATIONS
    # ==========================================

    st.divider()
    st.header("7. Email Notifications")

    st.write(
        "Send screening updates to the recruiter "
        "and shortlisting emails to eligible candidates."
    )

    st.info(
        "Email sending is disabled by default. "
        "Start with dry-run mode to preview messages."
    )

    # Actual sending requires BOTH:
    # 1. EMAIL_DRY_RUN=False in .env
    # 2. Explicit confirmation below.

    allow_actual_sending = st.checkbox(
        "I explicitly approve sending real emails "
        "to the configured test recipients.",
        value=False
    )

    dry_run = (
        settings.EMAIL_DRY_RUN
        or not allow_actual_sending
    )

    if settings.EMAIL_DRY_RUN:
        st.warning(
            "EMAIL_DRY_RUN is enabled in your .env. "
            "No actual emails will be sent."
        )

    if st.button(
        "Process Email Notifications",
        type="primary"
    ):

        try:

            records = get_all_screening_results()

            current_job_id = st.session_state.get("job_id")

            if not current_job_id:

                st.warning(
                    "Please analyze a job description first."
                )

            else:

                current_records = [
                    record for record in records
                    if record["job_id"] == current_job_id
                ]

                if not current_records:

                    st.warning(
                        "No saved screening records found for this job."
                    )

                else:

                    notification_results = []

                    for record in current_records:

                        # Recruiter notification for every
                        # candidate screening record.

                        recruiter_result = notify_recruiter(
                            record,
                            dry_run=dry_run
                        )

                        notification_results.append({
                            "candidate": record.get(
                                "candidate_name"
                            ),
                            "type": "Recruiter",
                            **recruiter_result
                        })

                        # Candidate email only if shortlisted.

                        candidate_result = notify_candidate(
                            record,
                            dry_run=dry_run
                        )

                        notification_results.append({
                            "candidate": record.get(
                                "candidate_name"
                            ),
                            "type": "Candidate",
                            **candidate_result
                        })

                    st.session_state[
                        "notification_results"
                    ] = notification_results

                    if dry_run:

                        st.success(
                            "Dry-run completed. "
                            "No emails were sent."
                        )

                    else:

                        st.success(
                            "Email notification processing completed."
                        )

        except Exception as error:

            st.error(
                f"Notification processing failed: {error}"
            )

    # Display notification outcomes.

    notification_results = st.session_state.get(
        "notification_results",
        []
    )

    if notification_results:

        st.subheader("Notification Results")

        for index, result in enumerate(notification_results):

            with st.expander(
                f"{result['candidate']} - {result['type']}"
            ):

                st.write(
                    "**Status:**",
                    result["status"]
                )

                st.write(
                    "**Message:**",
                    result["message"]
                )

                if result["status"] == "dry_run":

                    st.write(
                        "**Recipient:**",
                        result["recipient"]
                    )

                    st.write(
                        "**Subject:**",
                        result["subject"]
                    )

                    st.text_area(
                        "Email Preview",
                        value=result["body"],
                        height=220,
                        key=f"email_preview_{index}"
                    )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    main()
