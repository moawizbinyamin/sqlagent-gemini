# SQLAgent Setup Guide

This guide will help you set up the SQLAgent project to use Google's Gemini AI.

## 📋 Prerequisites

- Python 3.8+
- Google Gemini API key
- Virtual environment (recommended)

## 🚀 Installation Steps

### 1. Create and Activate Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (Git Bash):
source venv/Scripts/activate

# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

### 3. Set up Google Gemini API Key

#### Option A: Environment Variable
```bash
export GOOGLE_API_KEY=your_gemini_api_key_here
```

#### Option B: Create .env file
```bash
# Create .env file in the SQLAgent directory
echo "GOOGLE_API_KEY=your_gemini_api_key_here" > .env
```

**Get your API key from:** [Google AI Studio](https://aistudio.google.com/)

### 4. Initialize Database (Optional)

```bash
# Reset database to initial state (if needed)
python scripts/reset_db.py
```

## 🎯 Available Scripts

| Script | Description | Usage |
|--------|-------------|-------|
| `00_simple_llm.py` | Basic LLM demo without SQL tools | `python scripts/00_simple_llm.py` |
| `01_simple_agent.py` | Basic SQL agent with Gemini | `python scripts/01_simple_agent.py` |
| `02_risky_delete_demo.py` | ⚠️ Dangerous agent demo (educational) | `python scripts/02_risky_delete_demo.py` |
| `03_guardrailed_agent.py` | Secure SQL agent with safety controls | `python scripts/03_guardrailed_agent.py` |
| `04_complex_queries.py` | Advanced analytics capabilities | `python scripts/04_complex_queries.py` |
| `05_interactive_insights.py` | Interactive user interface | `python scripts/05_interactive_insights.py` |

## 🔧 Troubleshooting

### Common Issues

**"ModuleNotFoundError" for LangChain packages**
```bash
# Make sure virtual environment is activated
source venv/Scripts/activate  # Windows
pip install -r requirements.txt
```

**"Google API key not found"**
```bash
# Verify .env file exists and contains your API key
cat .env
# Should show: GOOGLE_API_KEY=your_key_here
```

**"Database file not found"**
```bash
# Reset the database
python scripts/reset_db.py
```

## 📦 Package Versions

The project uses these main packages:
- `langchain>=0.2.0` - Core LangChain framework
- `langchain-google-genai>=2.1.0` - Google Gemini integration
- `langchain-community>=0.2.0` - Community tools and utilities
- `SQLAlchemy>=2.0.0` - Database toolkit
- `pydantic>=2.0.0` - Data validation
- `python-dotenv>=1.0.0` - Environment variable management

## 🎉 You're Ready!

Once setup is complete, you can run any of the scripts. We recommend starting with:

```bash
# Interactive interface (most user-friendly)
python scripts/05_interactive_insights.py

# Or basic agent demo
python scripts/01_simple_agent.py
```

Happy analyzing! 🚀
