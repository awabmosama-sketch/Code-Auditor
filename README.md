```markdown
# 🔍 LangGraph Sequential Code Auditor

An AI-powered development tool that automatically scans, optimizes, and documents Python code using a sequential multi-agent pipeline powered by LangGraph and Google Gemini.

## 📋 Project Overview

### Problem Statement (Masla)
Developers often write unoptimized or insecure code due to time constraints. Manual code reviews are time-consuming and prone to human error, allowing small bugs to slip through.

### Solution (Hamara Solution)
We've built a **Sequential Multi-Agent Pipeline** where instead of relying on a single general prompt, a team of specialized AI agents work step-by-step to deliver accurate, refactored, and fully documented results.

## ✨ Key Features

### 1. **Automated Scanning & Refactoring** 🔐
- Identifies bugs and security vulnerabilities (SQL injection, unsafe operations).
- Detects code quality issues and anti-patterns.
- Checks PEP8 compliance automatically.
- Flags performance bottlenecks and applies fixes directly.

### 2. **Auto-Documentation** 📚
- Generates comprehensive README files with appropriate sections.
- Creates function docstrings following Google format.
- Provides practical usage examples and API references.

### 3. **Modern, Interactive UI** 🎬
- Built with Streamlit using a professional wide-screen layout.
- **4-Tab Result Dashboard**: Cleanly separates Audit Reports, Improved Code, Documentation, and Execution Logs.
- **Smart Syntax Highlighting**: Refactored code includes built-in syntax highlighting and a 1-click "Copy" button.
- **Sidebar Configuration**: Securely input your API key and toggle between Gemini models on the fly.
- **1-Click Sample Code**: Instantly load a buggy Python script to test the pipeline.

### 4. **Robust LLM Parsing** 🛡️
- Includes custom response sanitization (`_get_text`) to seamlessly handle different Google Generative AI response formats (strings vs. lists of content blocks), preventing pipeline crashes.

## 🏗️ Architecture

### Tech Stack
- **Orchestration**: LangGraph (agent workflow management)
- **Framework**: LangChain (`langchain-google-genai`)
- **LLMs**: Google Gemini (Supports `gemini-3.6-flash`, `gemini-1.5-pro`, etc.)
- **Frontend**: Streamlit 
- **Environment**: `python-dotenv`
- **Language**: Python 3.10+

### Sequential Pipeline Flow

```text
Raw Code
   ↓
[Scanner Agent] → Audit Report (security, quality, PEP8, performance)
   ↓
[Refactor Agent] → Clean, optimized code following best practices
   ↓
[Documentation Agent] → README + docstrings + usage examples
   ↓
[Finalize] → Combined output package

```

### State Management

Uses **TypedDict** for type-safe state passing between agents:

```python
class CodeAuditState(TypedDict):
    raw_code: str                    # Input code
    scan_report: dict                # Scanner output
    refactored_code: str             # Refactor output
    documentation: dict              # Docs output
    execution_log: list              # Agent execution timeline
    final_output: dict               # Combined results

```

## 🚀 Getting Started

### Prerequisites

* Python 3.10 or higher
* Google Gemini API key (free tier available at [Google AI Studio](https://aistudio.google.com/apikey))

### Installation

1. **Clone/Download the project**

```bash
cd langgraph-code-auditor

```

2. **Create a virtual environment**

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

```

3. **Install dependencies**
Ensure you have the required libraries installed:

```bash
pip install streamlit langgraph langchain-google-genai langchain-core python-dotenv

```

4. **Configure environment (Optional but Recommended)**

```bash
# Create a .env file in the root directory
echo "GOOGLE_API_KEY=your_api_key_here" > .env

```

*Note: You can also just paste your API key directly into the Streamlit UI sidebar.*

## 💻 Usage

### Option 1: Streamlit Web Interface (Recommended)

```bash
streamlit run streamlit_ui.py

```

This opens an interactive web interface at `http://localhost:8501` where you can:

* Paste your API key securely into the sidebar.
* Select your desired Gemini model (e.g., `gemini-3.6-flash`).
* Click "📝 Load Sample Code" to instantly test the system.
* Run the audit and explore the generated JSON, refactored code, and Markdown documentation across 4 clean tabs.

### Option 2: Direct Python Usage

```python
from code_auditor_graph import run_code_audit
from langchain_google_genai import ChatGoogleGenerativeAI
import json
import os

# Set your API key
os.environ["GOOGLE_API_KEY"] = "your_api_key_here"

# Initialize model (Using the latest recommended model)
model = ChatGoogleGenerativeAI(model="gemini-3.6-flash", temperature=0.2)

# Your code to audit
code = """
def calculate_score(user_id, db):
    query = "SELECT * FROM users WHERE id=" + str(user_id)
    result = db.execute(query)
    score=0
    for item in result:
        score = score + item['value']
    return score
"""

# Run audit
result = run_code_audit(code, model)

# Print results
print(json.dumps(result, indent=2))

```

## 📊 Output Structure

The final output is compiled into a comprehensive package:

```json
{
  "audit_report": {
    "security_issues": [...],
    "code_quality_issues": [...],
    "pep8_violations": [...],
    "performance_issues": [...],
    "overall_score": 45,
    "summary": "..."
  },
  "refactored_code": "def calculate_score(...)",
  "documentation": {
    "readme_content": "...",
    "docstrings": {...},
    "usage_examples": [...]
  },
  "execution_log": [
    {
      "agent": "Scanner",
      "timestamp": "2026-08-29T10:30:45",
      "status": "completed",
      "issues_found": 8
    }
  ],
  "completion_time": "2026-08-29T10:30:52"
}

```

## 🔧 Advanced Configuration

### Custom Model Selection

In `streamlit_ui.py`, you can easily expand the dropdown to include newer models as they are released:

```python
model_choice = st.selectbox(
    "Select Model",
    ["gemini-3.6-flash", "gemini-3.6-pro", "gemini-1.5-flash", "gemini-1.5-pro"]
)

```

### Extending Agents

Add custom agents by creating new classes in `code_auditor_graph.py`:

```python
class CustomAgent:
    def __init__(self, model):
        self.model = model
        self.name = "CustomAgent"
    
    def run(self, state: CodeAuditState) -> CodeAuditState:
        # Your custom logic here
        return state

# Add to graph builder
graph_builder.add_node("custom", lambda state: custom_agent.run(state))
graph_builder.add_edge("docs", "custom")
graph_builder.add_edge("custom", "finalize")

```

## 📝 File Structure

```text
langgraph-code-auditor/
├── code_auditor_graph.py      # Main LangGraph orchestration & Agent definitions
├── streamlit_ui.py            # Streamlit frontend & UI layouts
├── .env                       # Environment variables (API Key)
└── README.md                  # Project documentation

```

## 🚧 Limitations & Future Work

### Current Limitations

* Python-specific (though easily extensible to other languages).
* Requires an active internet connection for Google Gemini API calls.
* Dependent on LLM output formatting (mitigated via robust extraction methods).

### Planned Features

* Multi-language support (JavaScript, Go, Rust).
* Export functionality (Download results as a `.zip` file).
* Integration with CI/CD pipelines (GitHub Actions).
* Local model support (Ollama/Llama 3).

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

---

**Happy Auditing! 🚀**

```

```
