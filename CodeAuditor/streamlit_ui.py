import streamlit as st
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from code_auditor_graph import run_code_audit
from dotenv import load_dotenv

# Load environment variables (if you are using a .env file)
load_dotenv()

# ==========================================
# PAGE CONFIGURATION & SESSION STATE
# ==========================================
st.set_page_config(
    page_title="AI Code Auditor & Refactor",
    page_icon="🕵️‍♂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simplified Callback: Updates the text area's key directly
def load_sample_code():
    st.session_state.code_input_area = (
        "def calc(x, y):\n"
        "    import os\n"
        '    sql = "SELECT * FROM users WHERE id=" + str(x)\n'
        '    result = eval(input("Enter command: "))\n'
        "    return x + y\n"
    )

# ==========================================
# SIDEBAR (Configuration & API Key)
# ==========================================
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/python--v1.png", width=60)
    st.title("Settings")
    
    # API Key Input
    api_key_input = st.text_input(
        "Google API Key", 
        type="password", 
        placeholder="AIzaSy...",
        value=os.environ.get("GOOGLE_API_KEY", ""),
        help="Get this from Google AI Studio"
    )
    if api_key_input:
        os.environ["GOOGLE_API_KEY"] = api_key_input
    
    st.markdown("---")
    
    model_choice = st.selectbox(
        "Select Model",
        [
            "gemini-3.6-flash",  
            "gemini-3.6-pro",    
            "gemini-1.5-flash",  
            "gemini-1.5-pro"     
        ],
        index=0,
        help="Choose the LLM model for analysis. gemini-3.6-flash is recommended."
    )
    
    st.markdown("---")
    st.markdown("""
    ### How it works:
    1. **Scanner**: Finds bugs & PEP8 issues.
    2. **Refactor**: Fixes code & optimizes.
    3. **Docs**: Generates documentation.
    """)

# ==========================================
# MAIN UI
# ==========================================
st.title("🕵️‍♂️ AI Code Auditor & Auto-Refactor")
st.markdown("Paste your Python code below to run a multi-agent audit, fix security vulnerabilities, and generate documentation automatically.")

# Action buttons row
col1, col2 = st.columns([1, 5])
with col1:
    # Trigger the callback when clicked
    st.button("📝 Load Sample Code", on_click=load_sample_code)

# Input Area
code_input = st.text_area(
    "Source Code (Python):", 
    height=250, 
    placeholder="def my_function():\n    print('Hello World')",
    key="code_input_area"  # The callback updates this exact key
)

# Run Button
if st.button("🚀 Run Complete Audit", type="primary", use_container_width=True):
    if not os.environ.get("GOOGLE_API_KEY"):
        st.error("⚠️ Please enter your Google API Key in the sidebar first.")
    elif not code_input.strip():
        st.warning("⚠️ Please enter some Python code to audit.")
    else:
        with st.spinner("🤖 Agents are analyzing and refactoring your code... Please wait."):
            try:
                # Initialize Model
                model = ChatGoogleGenerativeAI(
                    model=model_choice,
                    temperature=0.2 
                )
                
                # Run the LangGraph Pipeline
                result = run_code_audit(code_input, model)
                
                st.success("✅ Audit & Refactoring Complete!")
                
                # ==========================================
                # RESULTS DISPLAY (TABS)
                # ==========================================
                tab1, tab2, tab3, tab4 = st.tabs([
                    "🐞 Audit Report", 
                    "✨ Improved Code", 
                    "📚 Documentation",
                    "⚙️ Execution Log"
                ])
                
                with tab1:
                    audit_data = result.get("audit_report", {})
                    score = audit_data.get("overall_score", "N/A")
                    st.metric(label="Overall Code Score", value=f"{score}/100")
                    st.subheader("Summary")
                    st.write(audit_data.get("summary", "No summary provided."))
                    with st.expander("View Detailed Finding Data (JSON)", expanded=True):
                        st.json(audit_data)

                with tab2:
                    st.subheader("Refactored Code")
                    st.info("💡 Hover over the top right of the code box to copy it.")
                    refactored = result.get("refactored_code", "# No code was generated.")
                    st.code(refactored, language="python")

                with tab3:
                    st.subheader("Generated Documentation")
                    docs = result.get("documentation", {})
                    readme = docs.get("readme_content")
                    if readme and readme != "Failed to parse documentation JSON output.":
                        st.markdown(readme)
                    else:
                        st.json(docs)

                with tab4:
                    st.subheader("Agent Pipeline Log")
                    st.json(result.get("execution_log", []))

            except Exception as e:
                st.error(f"❌ Error during audit: {str(e)}")