# ⚡ Quick Start Guide

Get the Code Auditor running in 5 minutes!

## Step 1: Setup (2 minutes)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
```

## Step 2: Get API Key (1 minute)

1. Go to https://aistudio.google.com/apikey
2. Click "Get API Key" → "Create API Key in new project"
3. Copy the key
4. Paste in `.env` file:
```
GOOGLE_API_KEY=paste_your_key_here
```

## Step 3: Run the App (2 minutes)

```bash
streamlit run streamlit_ui.py
```

Opens automatically at: `http://localhost:8501`

## Step 4: Audit Code

### Method A: Paste Code
1. Copy your Python code
2. Paste in the "Input Code" tab
3. Click "🚀 Start Code Audit"
4. Watch agents work in real-time!

### Method B: Upload File
1. Click "Upload a .py file"
2. Select your Python file
3. Click "🚀 Start Code Audit"

### Method C: Use Sample
1. Click "📋 Load Sample Code"
2. Click "🚀 Start Code Audit"

## Step 5: View Results

After audit completes, explore:
- **🔍 Scan Report**: Security issues, quality problems, PEP8 violations
- **✨ Refactored Code**: Optimized code with fixes applied
- **📚 Documentation**: README, docstrings, usage examples
- **📊 Execution Log**: Timeline of agent execution

## Troubleshooting

### Issue: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Issue: "API Key Error"
- Check `.env` file has correct key
- Verify key is active at https://aistudio.google.com/apikey

### Issue: "Timeout"
- Google API might be slow, try again
- Check internet connection

### Issue: "Invalid JSON"
- Some edge cases cause parsing errors
- Try simpler code or wait for fix

## Example Code to Try

```python
# Paste this to test
def get_user(id, database):
    query = "SELECT * FROM users WHERE id=" + str(id)
    user = database.execute(query)
    return user[0]
```

## Next Steps

- 📖 Read full README.md for advanced usage
- 🎯 Check examples/ folder for sample codes
- 🔧 Configure model and temperature in sidebar
- 💡 Explore extending agents in code_auditor_graph.py

## Support

If stuck:
1. Check README.md
2. Review code comments
3. Check LangGraph docs: https://python.langchain.com/docs/langgraph

**That's it! You're all set. Happy auditing! 🚀**
