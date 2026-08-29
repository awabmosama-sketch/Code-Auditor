"""
LangGraph Sequential Code Auditor - Main Orchestration
Coordinates Scanner → Refactor → Docs agents in a sequential pipeline
"""

from typing import TypedDict
from datetime import datetime
import json
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage


# ============================================================================
# UTILITY HELPERS
# ============================================================================

def _get_text(content) -> str:
    """Safely extract text from LLM response, handling both str and list formats."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        # Flatten list of dicts/strings into a single string
        return "".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in content)
    return str(content)


def extract_json(content: str) -> dict:
    """Helper to safely extract and parse JSON from LLM responses."""
    content = _get_text(content).strip()
    
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0]
    elif "```" in content:
        content = content.split("```")[1].split("```")[0]
    
    return json.loads(content.strip())


# ============================================================================
# STATE MANAGEMENT - TypedDict for complex data passing between agents
# ============================================================================

class CodeAuditState(TypedDict):
    """Central state object that flows through all agents"""
    raw_code: str
    scan_report: dict       # Scanner agent output
    refactored_code: str    # Refactor agent output
    documentation: dict     # Docs agent output
    execution_log: list     # Track agent execution
    final_output: dict      # Combined results


# ============================================================================
# AGENT IMPLEMENTATIONS
# ============================================================================

class ScannerAgent:
    """Agent 1: Scans code for bugs, security issues, and PEP8 violations"""
    
    def __init__(self, model):
        self.model = model
        self.name = "Scanner"
    
    def run(self, state: CodeAuditState) -> CodeAuditState:
        """Analyze code and generate audit report"""
        
        scan_prompt = (
            "You are an expert code auditor. Analyze the following Python code and generate a detailed audit report.\n\n"
            "CODE TO AUDIT:\n"
            "```python\n"
            f"{state['raw_code']}\n"
            "```\n\n"
            "Provide a JSON response with the following structure:\n"
            "{\n"
            '  "security_issues": [\n'
            '    {"severity": "high|medium|low", "type": "issue_type", "location": "line_x", "description": "details", "fix": "recommended_fix"}\n'
            '  ],\n'
            '  "code_quality_issues": [\n'
            '    {"issue": "description", "location": "line_x", "severity": "high|medium|low"}\n'
            '  ],\n'
            '  "pep8_violations": [\n'
            '    {"rule": "PEP8_RULE", "location": "line_x", "description": "what\'s wrong"}\n'
            '  ],\n'
            '  "performance_issues": [\n'
            '    {"issue": "description", "location": "line_x", "recommendation": "how_to_fix"}\n'
            '  ],\n'
            '  "overall_score": 85,\n'
            '  "summary": "Brief summary of findings"\n'
            "}\n\n"
            "Be thorough and provide actionable feedback. Return raw valid JSON."
        )
        
        response = self.model.invoke([HumanMessage(content=scan_prompt)])
        content_str = _get_text(response.content)
        
        try:
            scan_report = extract_json(content_str)
        except Exception:
            scan_report = {
                "security_issues": [],
                "code_quality_issues": [],
                "pep8_violations": [],
                "performance_issues": [],
                "overall_score": 0,
                "summary": "Failed to parse scanner output JSON."
            }
        
        state["scan_report"] = scan_report
        state["execution_log"].append({
            "agent": self.name,
            "timestamp": datetime.now().isoformat(),
            "status": "completed",
            "issues_found": len(scan_report.get("security_issues", [])) + 
                            len(scan_report.get("code_quality_issues", []))
        })
        
        return state


class RefactorAgent:
    """Agent 2: Refactors code based on audit findings"""
    
    def __init__(self, model):
        self.model = model
        self.name = "Refactor"
    
    def run(self, state: CodeAuditState) -> CodeAuditState:
        """Refactor code and apply fixes"""
        
        audit_json = json.dumps(state['scan_report'], indent=2)
        refactor_prompt = (
            "You are an expert Python developer. Based on the following code and audit report, refactor the code to:\n"
            "1. Fix all security issues\n"
            "2. Follow PEP8 standards\n"
            "3. Improve code quality\n"
            "4. Optimize performance where identified\n\n"
            "ORIGINAL CODE:\n"
            "```python\n"
            f"{state['raw_code']}\n"
            "```\n\n"
            "AUDIT REPORT:\n"
            f"{audit_json}\n\n"
            "Provide ONLY the refactored code in a code block, with:\n"
            "- Proper PEP8 formatting\n"
            "- Type hints where applicable\n"
            "- Inline comments explaining fixes\n"
            "- No removed functionality, only improvements\n\n"
            "Start your response directly with ```python"
        )
        
        response = self.model.invoke([HumanMessage(content=refactor_prompt)])
        content = _get_text(response.content)
        
        if "```python" in content:
            refactored = content.split("```python")[1].split("```")[0].strip()
        elif "```" in content:
            refactored = content.split("```")[1].split("```")[0].strip()
        else:
            refactored = content.strip()
        
        state["refactored_code"] = refactored
        state["execution_log"].append({
            "agent": self.name,
            "timestamp": datetime.now().isoformat(),
            "status": "completed",
            "code_lines": len(refactored.split('\n'))
        })
        
        return state


class DocsAgent:
    """Agent 3: Generates documentation and docstrings"""
    
    def __init__(self, model):
        self.model = model
        self.name = "Documentation"
    
    def run(self, state: CodeAuditState) -> CodeAuditState:
        """Generate documentation and docstrings"""
        
        docs_prompt = (
            "You are a technical documentation expert. Generate comprehensive documentation for the following code:\n\n"
            "REFACTORED CODE:\n"
            "```python\n"
            f"{state['refactored_code']}\n"
            "```\n\n"
            "Generate a JSON response containing:\n"
            "{\n"
            '  "readme_content": "Complete README.md content with sections: Overview, Installation, Usage, API Reference",\n'
            '  "docstrings": {\n'
            '    "function_name": "docstring in Google format with Args, Returns, Raises, Examples"\n'
            "  },\n"
            '  "code_annotations": {},\n'
            '  "usage_examples": [\n'
            '    {"scenario": "description", "code_example": "sample_code"}\n'
            "  ]\n"
            "}\n\n"
            "Ensure documentation is clear, complete, and follows Google docstring conventions. Return raw valid JSON."
        )
        
        response = self.model.invoke([HumanMessage(content=docs_prompt)])
        content_str = _get_text(response.content)
        
        try:
            docs = extract_json(content_str)
        except Exception:
            docs = {
                "readme_content": "Failed to parse documentation JSON output.",
                "docstrings": {},
                "code_annotations": {},
                "usage_examples": []
            }
        
        state["documentation"] = docs
        state["execution_log"].append({
            "agent": self.name,
            "timestamp": datetime.now().isoformat(),
            "status": "completed",
            "docs_sections": len(docs)
        })
        
        return state


# ============================================================================
# ROUTER & WORKFLOW LOGIC
# ============================================================================

def compile_final_output(state: CodeAuditState) -> CodeAuditState:
    """Compile all agent outputs into final result"""
    state["final_output"] = {
        "audit_report": state["scan_report"],
        "refactored_code": state["refactored_code"],
        "documentation": state["documentation"],
        "execution_log": state["execution_log"],
        "completion_time": datetime.now().isoformat()
    }
    return state


# ============================================================================
# GRAPH CONSTRUCTION
# ============================================================================

def build_code_audit_graph(model):
    """Build the sequential LangGraph workflow"""
    
    scanner = ScannerAgent(model)
    refactor = RefactorAgent(model)
    docs = DocsAgent(model)
    
    graph_builder = StateGraph(CodeAuditState)
    
    graph_builder.add_node("scanner", lambda state: scanner.run(state))
    graph_builder.add_node("refactor", lambda state: refactor.run(state))
    graph_builder.add_node("docs", lambda state: docs.run(state))
    graph_builder.add_node("finalize", compile_final_output)
    
    graph_builder.add_edge(START, "scanner")
    graph_builder.add_edge("scanner", "refactor")
    graph_builder.add_edge("refactor", "docs")
    graph_builder.add_edge("docs", "finalize")
    graph_builder.add_edge("finalize", END)
    
    return graph_builder.compile()


# ============================================================================
# EXECUTION HELPER
# ============================================================================

def run_code_audit(raw_code: str, model) -> dict:
    """Execute the complete audit pipeline"""
    
    initial_state: CodeAuditState = {
        "raw_code": raw_code,
        "scan_report": {},
        "refactored_code": "",
        "documentation": {},
        "execution_log": [],
        "final_output": {}
    }
    
    graph = build_code_audit_graph(model)
    final_state = graph.invoke(initial_state)
    
    return final_state["final_output"]


if __name__ == "__main__":
    sample_code = (
        "def calc(x, y):\n"
        "    import os\n"
        '    sql = "SELECT * FROM users WHERE id=" + str(x)\n'
        '    result = eval(input("Enter command: "))\n'
        "    return x + y\n"
    )
    
    model = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash", 
        temperature=0.7
    )
    
    print("Starting Code Audit Pipeline...\n")
    result = run_code_audit(sample_code, model)
    print(json.dumps(result, indent=2))