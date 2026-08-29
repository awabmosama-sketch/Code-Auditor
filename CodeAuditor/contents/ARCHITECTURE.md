# 🏗️ Architecture Documentation

Comprehensive technical documentation of the LangGraph Sequential Code Auditor

## Table of Contents
1. [System Overview](#system-overview)
2. [Agent Design](#agent-design)
3. [State Management](#state-management)
4. [Workflow & Control Flow](#workflow--control-flow)
5. [Type Safety](#type-safety)
6. [Integration Points](#integration-points)
7. [Error Handling](#error-handling)
8. [Performance Considerations](#performance-considerations)

---

## System Overview

### High-Level Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Streamlit Web Interface                       │
│                  (Code Input + Result Display)                    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   LangGraph Orchestrator                          │
│                 (code_auditor_graph.py)                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │   Scanner    │  │   Refactor   │  │    Docs      │           │
│  │    Agent     │  │    Agent     │  │    Agent     │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
│         │                  │                 │                   │
│         └──────────────────┴─────────────────┘                   │
│                            │                                     │
│                    ┌────────▼────────┐                           │
│                    │ State Management │                           │
│                    │   (TypedDict)    │                           │
│                    └─────────────────┘                           │
│                                                                   │
└────────────────┬──────────────────────────────────────────┬─────┘
                 │                                          │
    ┌────────────▼──────────┐                   ┌──────────▼────────┐
    │   Google Gemini API   │                   │  State Updates    │
    │   (LLM Backend)       │                   │  (Session State)  │
    └───────────────────────┘                   └───────────────────┘
```

### Component Breakdown

| Component | Purpose | Language | Dependencies |
|-----------|---------|----------|--------------|
| `code_auditor_graph.py` | Core orchestration & agents | Python | LangGraph, LangChain, Google Gemini |
| `streamlit_ui.py` | User interface & visualization | Python/HTML | Streamlit, JSON |
| State Management | Type-safe data passing | Python TypedDict | Pydantic (optional) |
| Google Gemini | LLM Backend | External API | - |

---

## Agent Design

### Architecture Pattern: Sequential Agent Pipeline

Each agent follows this pattern:

```python
class Agent:
    def __init__(self, model):
        self.model = model          # Initialized once
        self.name = "AgentName"     # For logging
    
    def run(self, state: CodeAuditState) -> CodeAuditState:
        # 1. Extract relevant data from state
        # 2. Build specialized prompt
        # 3. Call LLM via LangChain
        # 4. Parse response
        # 5. Update state with results
        # 6. Log execution
        return state
```

### Agent 1: Scanner Agent 🔍

**Responsibility**: Analyze code for issues

**Input**: Raw code string
**Output**: Structured audit report

```python
{
    "security_issues": [
        {
            "severity": "high|medium|low",
            "type": "SQL Injection",
            "location": "line_15",
            "description": "String concatenation in SQL query",
            "fix": "Use parameterized queries"
        }
    ],
    "code_quality_issues": [...],
    "pep8_violations": [...],
    "performance_issues": [...],
    "overall_score": 0-100,
    "summary": "Overall assessment"
}
```

**Prompt Strategy**:
- Provides structured output format (JSON)
- Categorizes issues by type and severity
- Includes specific locations and fixes
- Requests actionable recommendations

**Agent Flow**:
```
Input: Raw code
  ↓
Build scan prompt with JSON schema
  ↓
Call Gemini API
  ↓
Parse JSON response
  ↓
Update state["scan_report"]
  ↓
Log execution metrics
  ↓
Return updated state
```

### Agent 2: Refactor Agent ✨

**Responsibility**: Fix issues and improve code

**Input**: Original code + audit report
**Output**: Refactored, production-ready code

**Key Features**:
- Preserves all functionality
- Applies all recommended fixes
- Adds type hints where missing
- Follows PEP8 strictly
- Includes helpful comments

**Prompt Strategy**:
- References both original code AND audit report
- Explicitly prohibits removing functionality
- Requests inline comments explaining fixes
- Specifies PEP8 compliance

**Agent Flow**:
```
Input: Original code + scan_report
  ↓
Build refactor prompt with both inputs
  ↓
Call Gemini API
  ↓
Extract code from markdown code block
  ↓
Update state["refactored_code"]
  ↓
Log code metrics (line count, etc)
  ↓
Return updated state
```

### Agent 3: Documentation Agent 📚

**Responsibility**: Generate complete documentation

**Input**: Refactored code
**Output**: README, docstrings, examples

```python
{
    "readme_content": "Complete README.md with sections...",
    "docstrings": {
        "function_name": "Google-format docstring...",
        ...
    },
    "usage_examples": [
        {
            "scenario": "Description",
            "code_example": "Python code..."
        }
    ]
}
```

**Documentation Standards**:
- Google-style docstrings (Args, Returns, Raises, Examples)
- Comprehensive README sections
- Real-world usage examples
- Clear explanations of parameters

**Agent Flow**:
```
Input: Refactored code
  ↓
Build docs prompt
  ↓
Call Gemini API
  ↓
Parse JSON response
  ↓
Update state["documentation"]
  ↓
Log doc count and types
  ↓
Return updated state
```

---

## State Management

### Central State Object

The `CodeAuditState` TypedDict serves as the single source of truth:

```python
class CodeAuditState(TypedDict):
    raw_code: str                      # Original code to audit
    scan_report: dict                  # Scanner output (JSON)
    refactored_code: str               # Fixed code
    documentation: dict                # Docs (JSON)
    execution_log: list                # Agent timeline
    final_output: dict                 # Combined result
```

### State Flow

```
START
  │
  ├─ Initialize state
  │  {
  │    raw_code: input,
  │    scan_report: {},
  │    refactored_code: "",
  │    documentation: {},
  │    execution_log: [],
  │    final_output: {}
  │  }
  │
  ├─ SCANNER NODE
  │  - Reads: raw_code
  │  - Updates: scan_report, execution_log
  │
  ├─ REFACTOR NODE
  │  - Reads: raw_code, scan_report
  │  - Updates: refactored_code, execution_log
  │
  ├─ DOCS NODE
  │  - Reads: refactored_code
  │  - Updates: documentation, execution_log
  │
  ├─ FINALIZE NODE
  │  - Reads: All fields
  │  - Creates: final_output
  │
  └─ END
```

### Type Safety Benefits

1. **IDE Support**: Full autocomplete for state keys
2. **Runtime Validation**: Pydantic can validate if enabled
3. **Documentation**: Clear intent of data flow
4. **Error Prevention**: Catches typos at development time

### Accessing State

```python
# In any agent
def run(self, state: CodeAuditState) -> CodeAuditState:
    # Read from state
    code = state["raw_code"]
    report = state["scan_report"]
    
    # Update state
    state["refactored_code"] = new_code
    state["execution_log"].append(log_entry)
    
    return state  # Always return modified state
```

---

## Workflow & Control Flow

### Sequential Pipeline Guarantee

LangGraph ensures strict sequencing:

```python
graph_builder.add_edge(START, "scanner")        # Always first
graph_builder.add_edge("scanner", "refactor")   # Then refactor
graph_builder.add_edge("refactor", "docs")      # Then docs
graph_builder.add_edge("docs", "finalize")      # Then finalize
graph_builder.add_edge("finalize", END)         # Always last
```

**Why Sequential?**
- Scanner output informs Refactor decisions
- Refactor output must exist before Documentation
- Each agent builds on previous results
- No circular dependencies

### Node Execution

Each node is atomic:

```python
# Node definition
graph_builder.add_node("scanner", lambda state: scanner.run(state))

# Execution guarantee
# 1. Node receives full state
# 2. Node processes atomically
# 3. Node returns complete state
# 4. LangGraph validates return type
# 5. Next node receives updated state
```

### Error Handling Strategy

If any node fails:
1. Exception is caught in Streamlit
2. Error message displayed to user
3. Partial results available
4. State remains consistent

---

## Type Safety

### TypedDict Advantages

```python
class CodeAuditState(TypedDict):
    raw_code: str              # Required, must be str
    scan_report: dict          # Required, must be dict
    # ...
```

**Mypy Checking** (optional):
```bash
mypy code_auditor_graph.py --strict
```

### JSON Parsing Safety

Agents return JSON, we parse safely:

```python
def safe_parse(response_content):
    try:
        # Try direct parsing
        return json.loads(response_content)
    except json.JSONDecodeError:
        # Try extracting from markdown
        if "```json" in response_content:
            content = response_content.split("```json")[1].split("```")[0]
            return json.loads(content)
        raise ValueError("Could not parse response")
```

---

## Integration Points

### Google Gemini Integration

```python
from langchain_google_genai import ChatGoogleGenerativeAI

model = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.7,
    max_tokens=4096
)

# Invoke via LangChain's standard interface
response = model.invoke([HumanMessage(content=prompt)])
```

**Why LangChain?**
- Abstracts LLM provider
- Handles retries and rate limiting
- Structured output support
- Error handling

### Streamlit Integration

```python
# Session state persists across reruns
if "audit_result" not in st.session_state:
    st.session_state.audit_result = None

# Trigger graph execution
if st.button("Run Audit"):
    result = run_code_audit(code, model)
    st.session_state.audit_result = result
    st.rerun()  # Rerun to display results
```

---

## Error Handling

### Multi-Layer Error Handling

**Layer 1: Agent Level**
```python
try:
    response = self.model.invoke(...)
    result = json.loads(response.content)
except json.JSONDecodeError:
    # Fallback parsing
except Exception as e:
    # Log and re-raise
```

**Layer 2: Graph Level**
```python
try:
    final_state = graph.invoke(initial_state)
except Exception as e:
    # Partial results available in state
    # Return what we have
```

**Layer 3: UI Level**
```python
try:
    result = run_code_audit(code, model)
except Exception as e:
    st.error(f"Error: {str(e)}")
    st.exception(e)  # Show full traceback
```

### Graceful Degradation

If a node fails:
- Previous nodes' results are retained
- User can see partial results
- Clear error message provided
- Can retry with modified input

---

## Performance Considerations

### Token Usage Estimation

```
Scanner:        ~2000 tokens (input + output)
Refactor:       ~3000 tokens (larger response)
Documentation:  ~2500 tokens (detailed docs)
────────────────────────────
Total:          ~7500 tokens per audit
Cost:           ~$0.02-0.05 per audit (Gemini Flash)
```

### Optimization Strategies

**1. Model Selection**
- Use `gemini-1.5-flash` for speed & cost
- Use `gemini-1.5-pro` for quality (if needed)

**2. Prompt Optimization**
- Minimal, focused prompts
- Structured output (JSON) reduces token use
- No redundant information

**3. Caching** (Future)
- Cache scan results for duplicate code
- Reuse common patterns
- Store audit history

### Latency Profile

```
Scanner Agent:       10-15 seconds (API call)
Refactor Agent:      15-20 seconds (complex transformations)
Documentation Agent:  8-12 seconds (template-based)
Network overhead:    2-3 seconds
────────────────────────────────
Total:               35-50 seconds typical
```

**Factors Affecting Duration**:
- Code complexity
- Google API load
- Network latency
- Model selection

### Memory Usage

```
State object:       ~50 KB (typical)
Session cache:      ~1 MB (multiple audits)
Model weights:      On Google servers (not local)
Total per session:  <5 MB
```

---

## Extensibility

### Adding a New Agent

```python
class CustomAgent:
    def __init__(self, model):
        self.model = model
        self.name = "Custom"
    
    def run(self, state: CodeAuditState) -> CodeAuditState:
        # Custom logic
        state["custom_field"] = result
        state["execution_log"].append({...})
        return state

# Register in graph
custom_agent = CustomAgent(model)
graph_builder.add_node("custom", lambda s: custom_agent.run(s))
graph_builder.add_edge("previous_node", "custom")
```

### Supporting New Languages

```python
class JavaScriptScanner(ScannerAgent):
    def run(self, state: CodeAuditState) -> CodeAuditState:
        prompt = f"""
        Analyze this JavaScript code:
        ```javascript
        {state['raw_code']}
        ```
        ...
        """
        # Rest is same
```

---

## Monitoring & Observability

### Execution Log Structure

```python
{
    "agent": "Scanner",
    "timestamp": "2026-08-29T10:30:45.123Z",
    "status": "completed",
    "issues_found": 8,
    "tokens_used": 2100,
    "duration_seconds": 12.4
}
```

### Debugging with LangSmith (Optional)

```python
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your_key"
```

Traces each LLM call in dashboard.

---

## Testing Strategy

### Unit Tests

```python
def test_scanner_identifies_sql_injection():
    code = "query = 'SELECT * WHERE id=' + str(id)"
    result = scanner.run({"raw_code": code, ...})
    assert "SQL" in result["scan_report"]["summary"]
```

### Integration Tests

```python
def test_full_pipeline():
    result = run_code_audit(sample_code, model)
    assert result["audit_report"]
    assert result["refactored_code"]
    assert result["documentation"]
```

---

## Conclusion

The architecture provides:
- ✅ **Clarity**: Clear agent responsibilities
- ✅ **Maintainability**: Modular design
- ✅ **Extensibility**: Easy to add agents
- ✅ **Type Safety**: Full type hints
- ✅ **Observability**: Complete logging
- ✅ **Reliability**: Error handling at all levels

For questions or improvements, refer to the main README.md or check LangGraph documentation.
