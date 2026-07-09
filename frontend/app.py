import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os

# Set page config
st.set_page_config(
    page_title="AI Response Evaluation System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# FastAPI Backend URL
BACKEND_URL = "http://localhost:8000"

# Inject Custom CSS for premium styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .main-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 800;
        font-size: 3rem;
        background: linear-gradient(135deg, #6C63FF 0%, #3F3D56 50%, #4E65FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .subtitle {
        font-size: 1.1rem;
        color: #88888b;
        margin-bottom: 2rem;
    }
    
    /* Styled container for cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-2px);
        border-color: rgba(78, 101, 255, 0.4);
    }
    
    .section-header {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1.5rem;
        color: #ffffff;
        margin-bottom: 15px;
        border-bottom: 2px solid rgba(78, 101, 255, 0.3);
        padding-bottom: 8px;
    }
    
    /* Status badges */
    .badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .badge-pending {
        background-color: rgba(255, 179, 0, 0.15);
        color: #FFB300;
        border: 1px solid rgba(255, 179, 0, 0.3);
    }
    .badge-processing {
        background-color: rgba(30, 144, 255, 0.15);
        color: #1E90FF;
        border: 1px solid rgba(30, 144, 255, 0.3);
    }
    .badge-evaluated {
        background-color: rgba(0, 200, 83, 0.15);
        color: #00C853;
        border: 1px solid rgba(0, 200, 83, 0.3);
    }
    .badge-excellent {
        background-color: rgba(0, 200, 83, 0.15);
        color: #00C853;
        border: 1px solid rgba(0, 200, 83, 0.3);
    }
    .badge-pass {
        background-color: rgba(30, 144, 255, 0.15);
        color: #1E90FF;
        border: 1px solid rgba(30, 144, 255, 0.3);
    }
    .badge-needs_improvement {
        background-color: rgba(255, 179, 0, 0.15);
        color: #FFB300;
        border: 1px solid rgba(255, 179, 0, 0.3);
    }
    .badge-fail {
        background-color: rgba(244, 67, 54, 0.15);
        color: #F44336;
        border: 1px solid rgba(244, 67, 54, 0.3);
    }
    
    /* Info items */
    .info-label {
        font-weight: 600;
        color: #4E65FF;
        margin-top: 15px;
        font-size: 0.95rem;
    }
    
    .info-value {
        background: rgba(0, 0, 0, 0.15);
        padding: 12px;
        border-radius: 8px;
        margin-bottom: 12px;
        border-left: 3px solid #4E65FF;
        white-space: pre-wrap;
        font-family: inherit;
        font-size: 0.95rem;
    }
    
    .success-container {
        border-left: 4px solid #00C853;
        background: rgba(0, 200, 83, 0.05);
        padding: 20px;
        border-radius: 8px;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Title Area
st.markdown('<div class="main-title">AI Evaluation Hub</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Module 1: Evaluation Input & Persistence Console</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🤖 Module Info")
    st.markdown("**Module**: 1. Evaluation Input")
    st.markdown("**Database**: SQLite (`evaluation.db`)")
    st.markdown("**Submission Limit**: 10,000 chars / field")
    
    st.markdown("---")
    st.markdown("### 📡 Backend API Status")
    try:
        health_check = requests.get(f"{BACKEND_URL}/")
        if health_check.status_code == 200:
            st.success("API Connected Successfully")
        else:
            st.error(f"API Connected (Status {health_check.status_code})")
    except Exception:
        st.error("API Connection Failed")
        st.info("💡 Ensure uvicorn is running: \n`uvicorn backend.main:app --reload`")

# Initialize session state for selected ID
if "selected_submission_id" not in st.session_state:
    st.session_state.selected_submission_id = None

# Create tabs
tab1, tab2, tab3 = st.tabs([
    "📤 New Evaluation Request", 
    "📊 Active Evaluation Dashboard", 
    "📋 Submission Registry"
])

with tab1:
    st.markdown('<div class="section-header">Create Evaluation Submission</div>', unsafe_allow_html=True)
    
    with st.form("submission_form"):
        col1, col2 = st.columns([1, 1])
        
        with col1:
            question = st.text_area(
                "Question*",
                height=150,
                placeholder="Enter the prompt or question asked to the AI model...",
                help="Maximum 10,000 characters. Cannot be empty."
            )
            
            ai_response = st.text_area(
                "AI Response*",
                height=200,
                placeholder="Paste the response generated by the AI model...",
                help="Maximum 10,000 characters. Cannot be empty."
            )
            
        with col2:
            reference_answer = st.text_area(
                "Reference Answer (Optional)",
                height=150,
                placeholder="Enter the ground-truth or target answer for comparison...",
                help="Maximum 10,000 characters."
            )
            
            st.markdown("**Source Document (Optional)**")
            doc_input_method = st.radio(
                "Input Method",
                ["Plain Text", "File Upload (.txt, .pdf)"],
                horizontal=True,
                label_visibility="collapsed"
            )
            
            source_document_text = None
            source_document_file = None
            
            if doc_input_method == "Plain Text":
                source_document_text = st.text_area(
                    "Source Document Text",
                    height=130,
                    placeholder="Paste the background text or retrieval context...",
                    label_visibility="collapsed"
                )
            else:
                source_document_file = st.file_uploader(
                    "Upload File",
                    type=["txt", "pdf"],
                    label_visibility="collapsed"
                )

        st.markdown("---")
        submit_btn = st.form_submit_button("Submit for Evaluation")

    if submit_btn:
        if not question.strip():
            st.error("Validation Error: 'Question' cannot be empty or only whitespace.")
        elif not ai_response.strip():
            st.error("Validation Error: 'AI Response' cannot be empty or only whitespace.")
        elif len(question) > 10000 or len(ai_response) > 10000:
            st.error("Validation Error: Input fields cannot exceed 10,000 characters.")
        else:
            with st.spinner("Persisting and evaluating submission..."):
                payload = {
                    "question": question.strip(),
                    "ai_response": ai_response.strip(),
                    "reference_answer": reference_answer.strip() if reference_answer else "",
                    "submission_type": "single"
                }
                
                files = None
                if doc_input_method == "File Upload" and source_document_file is not None:
                    files = {
                        "source_file": (
                            source_document_file.name,
                            source_document_file.getvalue(),
                            source_document_file.type
                        )
                    }
                else:
                    payload["source_document"] = source_document_text.strip() if source_document_text else ""

                try:
                    res = requests.post(
                        f"{BACKEND_URL}/submissions",
                        data=payload,
                        files=files
                    )
                    
                    if res.status_code == 201:
                        data = res.json()
                        st.session_state.selected_submission_id = data["id"]
                        
                        st.markdown(f"""
                        <div class="success-container">
                            <h4 style="color:#00C853; margin-top:0;">🎉 Submission Successfully Evaluated!</h4>
                            <p>Submission ID: <code style="font-size:1.1rem; color:#4E65FF;">{data['id']}</code></p>
                            <p><b>AI Model Detected</b>: {data.get('detected_model')} ({int(data.get('model_confidence', 0)*100)}% Confidence)</p>
                            <p><b>Overall Score</b>: {data.get('overall_score')} / 5.0</p>
                            <p><b>Verdict</b>: <span class="badge badge-{data.get('verdict','').lower()}">{data.get('verdict')}</span></p>
                            <p>💡 Results have been loaded. Please switch to the <b>📊 Active Evaluation Dashboard</b> tab to inspect the full report.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        error_detail = res.json().get("detail", "Unknown server error")
                        st.error(f"Error {res.status_code} from Backend: {error_detail}")
                except Exception as e:
                    st.error(f"Failed to submit: {str(e)}")

with tab2:
    st.markdown('<div class="section-header">Active Evaluation Dashboard</div>', unsafe_allow_html=True)
    
    active_id = st.session_state.selected_submission_id
    if not active_id:
        st.info("💡 No submission is currently active. Submit a prompt in 'New Evaluation Request' or select a submission from the 'Submission Registry' tab to view the dashboard.")
    else:
        try:
            res = requests.get(f"{BACKEND_URL}/submissions/{active_id}")
            if res.status_code == 200:
                sub = res.json()
                
                # Render AI Model Attribution Card
                st.markdown(f"""
                <div class="glass-card" style="border-left: 5px solid #4E65FF;">
                    <h3 style="margin-top:0; color:#4E65FF; font-family:'Outfit';">🤖 AI Model Attribution</h3>
                    <div style="display:flex; gap:30px; margin-bottom:15px; flex-wrap:wrap;">
                        <div>
                            <span style="color:#888; font-size:0.85rem; display:block;">DETECTED MODEL</span>
                            <strong style="font-size:1.3rem; color:#fff;">{sub.get('detected_model')}</strong>
                        </div>
                        <div>
                            <span style="color:#888; font-size:0.85rem; display:block;">CONFIDENCE</span>
                            <strong style="font-size:1.3rem; color:#4E65FF;">{int(sub.get('model_confidence', 0) * 100)}%</strong>
                        </div>
                        <div>
                            <span style="color:#888; font-size:0.85rem; display:block;">MODEL CATEGORY</span>
                            <strong style="font-size:1.3rem; color:#fff;">{sub.get('model_category')}</strong>
                        </div>
                    </div>
                    <div class="info-value" style="margin-bottom:0; background:rgba(0,0,0,0.2); font-style:italic;">
                        {sub.get('model_explanation')}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Verdict & Overall Score row
                st.markdown('<div class="section-header">🏆 Evaluation Scores & Verdict</div>', unsafe_allow_html=True)
                m_col1, m_col2 = st.columns(2)
                with m_col1:
                    verdict_val = sub.get("verdict", "PENDING")
                    verdict_badge_class = f"badge-{verdict_val.lower()}" if verdict_val else "badge-pending"
                    st.markdown(f'<div class="info-label">Overall Verdict:</div> <span class="badge {verdict_badge_class}" style="font-size:1.4rem; padding:8px 24px; font-weight:800; border-radius:24px; box-shadow:0 4px 10px rgba(0,0,0,0.2);">{verdict_val}</span>', unsafe_allow_html=True)
                with m_col2:
                    st.markdown(f'<div class="info-label">Overall Evaluation Score:</div> <div style="font-size:2.5rem; font-weight:800; color:#4E65FF; font-family:\'Outfit\';">{sub.get("overall_score")} <span style="font-size:1.2rem; color:#888;">/ 5.0</span></div>', unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Multi-Agent Score Cards Grid
                st.markdown('<h4 style="font-family:\'Outfit\'; margin-bottom:15px; color:#fff;">🔍 Agent Judge Breakdown</h4>', unsafe_allow_html=True)
                s_col1, s_col2 = st.columns(2)
                with s_col1:
                    st.markdown(f"""
                    <div class="glass-card" style="border-top: 3px solid #FFB300;">
                        <h4 style="margin:0 0 10px 0; color:#FFB300;">🎯 Relevance Agent: {sub.get("relevance_score")} / 5.0</h4>
                        <p style="font-size:0.95rem; margin:0; line-height:1.5; color:#ddd;">{sub.get("relevance_reasoning")}</p>
                    </div>
                    <div class="glass-card" style="border-top: 3px solid #1E90FF;">
                        <h4 style="margin:0 0 10px 0; color:#1E90FF;">⚖️ Accuracy Agent: {sub.get("accuracy_score")} / 5.0</h4>
                        <p style="font-size:0.95rem; margin:0; line-height:1.5; color:#ddd;">{sub.get("accuracy_reasoning")}</p>
                    </div>
                    """, unsafe_allow_html=True)
                with s_col2:
                    st.markdown(f"""
                    <div class="glass-card" style="border-top: 3px solid #00C853;">
                        <h4 style="margin:0 0 10px 0; color:#00C853;">🛡️ Hallucination Agent: {sub.get("hallucination_score")} / 5.0</h4>
                        <p style="font-size:0.95rem; margin:0; line-height:1.5; color:#ddd;">{sub.get("hallucination_reasoning")}</p>
                    </div>
                    <div class="glass-card" style="border-top: 3px solid #92EFFD;">
                        <h4 style="margin:0 0 10px 0; color:#92EFFD;">⚡ Completeness Agent: {sub.get("completeness_score")} / 5.0</h4>
                        <p style="font-size:0.95rem; margin:0; line-height:1.5; color:#ddd;">{sub.get("completeness_reasoning")}</p>
                    </div>
                    """, unsafe_allow_html=True)

                # Question & Answers Detail Expanders
                st.markdown('<div class="section-header">📝 Input & Reference Data Details</div>', unsafe_allow_html=True)
                exp1, exp2 = st.columns(2)
                with exp1:
                    with st.expander("Show Question & AI Response", expanded=True):
                        st.markdown('<div class="info-label">Question:</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="info-value">{sub.get("question")}</div>', unsafe_allow_html=True)
                        st.markdown('<div class="info-label">AI Response:</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="info-value">{sub.get("ai_response")}</div>', unsafe_allow_html=True)
                with exp2:
                    with st.expander("Show Reference Answer & Context", expanded=True):
                        if sub.get("reference_answer"):
                            st.markdown('<div class="info-label">Reference Answer:</div>', unsafe_allow_html=True)
                            st.markdown(f'<div class="info-value">{sub.get("reference_answer")}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="info-label">Reference Answer:</div>', unsafe_allow_html=True)
                            st.markdown('<div class="info-value" style="color:#888;">No reference answer was provided.</div>', unsafe_allow_html=True)
                        
                        if sub.get("source_document"):
                            src_doc = sub["source_document"]
                            if src_doc.startswith("backend") and ("uploads" in src_doc):
                                filename = os.path.basename(src_doc)
                                download_url = f"{BACKEND_URL}/uploads/{filename}"
                                st.markdown(f'<div class="info-label">Uploaded Source File:</div> <a href="{download_url}" target="_blank" style="text-decoration:none; font-weight:600; color:#4E65FF;">📥 Open/Download {filename}</a>', unsafe_allow_html=True)
                                
                                workspace_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                                full_file_path = os.path.join(workspace_root, src_doc.replace("\\", "/"))
                                if os.path.exists(full_file_path):
                                    st.markdown('<div class="info-label">Extracted File Content Preview:</div>', unsafe_allow_html=True)
                                    try:
                                        if filename.lower().endswith(".txt"):
                                            with open(full_file_path, "r", encoding="utf-8", errors="ignore") as f:
                                                preview = f.read(1000)
                                            st.markdown(f'<div class="info-value">{preview}...</div>', unsafe_allow_html=True)
                                        elif filename.lower().endswith(".pdf"):
                                            from pypdf import PdfReader
                                            reader = PdfReader(full_file_path)
                                            preview = ""
                                            for page_idx in range(min(3, len(reader.pages))):
                                                t = reader.pages[page_idx].extract_text()
                                                if t:
                                                    preview += t + "\n"
                                            st.markdown(f'<div class="info-value">{preview[:1000]}...</div>', unsafe_allow_html=True)
                                    except Exception as e:
                                        st.error(f"Error loading preview: {str(e)}")
                            else:
                                st.markdown('<div class="info-label">Source Document Context:</div>', unsafe_allow_html=True)
                                st.markdown(f'<div class="info-value">{src_doc}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="info-label">Source Context:</div>', unsafe_allow_html=True)
                            st.markdown('<div class="info-value" style="color:#888;">No context document was provided.</div>', unsafe_allow_html=True)
            else:
                st.error(f"Failed to fetch submission details for ID {active_id}.")
        except Exception as e:
            st.error(f"Error loading active dashboard: {str(e)}")

with tab3:
    st.markdown('<div class="section-header">Submission Registry</div>', unsafe_allow_html=True)
    
    if st.button("🔄 Refresh Registry List"):
        st.rerun()

    try:
        response = requests.get(f"{BACKEND_URL}/submissions")
        if response.status_code == 200:
            submissions = response.json()
            
            if not submissions:
                st.info("No submissions found. Submit a new evaluation request to populate this registry.")
            else:
                df_data = []
                for sub in submissions:
                    created_at_dt = datetime.fromisoformat(sub["created_at"].replace("Z", "+00:00"))
                    formatted_time = created_at_dt.strftime("%Y-%m-%d %H:%M:%S")
                    
                    df_data.append({
                        "ID": sub["id"],
                        "Question": sub["question"][:60] + "..." if len(sub["question"]) > 60 else sub["question"],
                        "AI Model": sub.get("detected_model", "Unknown"),
                        "Score": sub.get("overall_score", 0.0),
                        "Verdict": sub.get("verdict", "N/A"),
                        "Created At": formatted_time,
                    })
                
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True)
                
                st.markdown("---")
                st.markdown('<div class="section-header">View Registry Entry in Dashboard</div>', unsafe_allow_html=True)
                
                selected_id = st.selectbox(
                    "Select a Submission ID to load into the dashboard:",
                    options=[sub["id"] for sub in submissions],
                    index=0
                )
                
                if st.button("⚡ Load Selection into Active Dashboard"):
                    st.session_state.selected_submission_id = selected_id
                    st.success(f"Loaded ID {selected_id} into Active Dashboard. Switch to the Dashboard tab to view details!")
                    st.rerun()
        else:
            st.error(f"Error {response.status_code} fetching registry from backend.")
    except Exception as e:
        st.error(f"Failed to fetch registry list: {str(e)}")
