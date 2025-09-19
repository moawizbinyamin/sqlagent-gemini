"""
Interactive SQL Agent - User-Driven Database Insights

This script creates an interactive interface where users can ask for specific insights
from the database using natural language. It provides a menu-driven experience with
pre-defined insight categories and allows custom queries.

Features:
🔒 Same security guardrails as the guardrailed agent (read-only, validation, etc.)
💬 Interactive user interface with menu options
📊 Pre-defined insight categories (revenue, customers, products, etc.)
🎯 Custom natural language query support
🔄 Continuous interaction until user chooses to exit
📋 Helpful examples and guidance for users

Educational Purpose: Shows how to build user-friendly interfaces for SQL agents
that combine security with ease of use for business users.
"""

# Load environment variables first (including GOOGLE_API_KEY)
from dotenv import load_dotenv; load_dotenv()

# Core LangChain imports for agent functionality
from langchain_google_genai import ChatGoogleGenerativeAI  # Google Gemini integration
from langchain.agents import initialize_agent, AgentType  # Agent creation and configuration
from langchain.schema import SystemMessage  # System message formatting for agents
from langchain_community.utilities import SQLDatabase  # Database schema inspection utilities

# Data validation and tool creation imports
from pydantic import BaseModel, Field  # Data validation and serialization
from langchain.tools import BaseTool  # Base class for creating custom tools
from typing import Type  # Type hinting for better code documentation

# Database and utility imports
import sqlalchemy  # Database engine and connection management
import re  # Regular expressions for SQL pattern matching and validation
import sys  # System functions for user input and exit

# Database Configuration
DB_URL = "sqlite:///sql_agent_class.db"

# Create Database Engine
engine = sqlalchemy.create_engine(DB_URL)

class QueryInput(BaseModel):
    """
    Pydantic model for safe SQL query input validation.
    
    This model defines the expected input structure for the safe SQL execution tool.
    It includes clear documentation about what types of queries are allowed.
    """
    sql: str = Field(description="A single read-only SELECT statement, bounded with LIMIT when returning many rows.")

class SafeSQLTool(BaseTool):
    """
    SECURE SQL Tool - Only Allows Read-Only SELECT Operations
    
    This tool implements multiple layers of security to prevent dangerous SQL operations.
    It serves as a safe alternative to unrestricted SQL execution tools.
    """
    
    name: str = "execute_sql"
    description: str = "Execute exactly one SELECT statement; DML/DDL is forbidden."
    args_schema: Type[BaseModel] = QueryInput

    def _run(self, sql: str) -> str | dict:
        """Execute SQL with comprehensive security validation."""
        
        # Step 1: Clean and normalize input
        s = sql.strip().rstrip(";")
        
        # Step 2: Dangerous operation detection
        if re.search(r"\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER|CREATE|REPLACE)\b", s, re.I):
            return "ERROR: write operations are not allowed."
        
        # Step 3: Multiple statement prevention
        if ";" in s:
            return "ERROR: multiple statements are not allowed."
        
        # Step 4: Whitelist validation
        if not re.match(r"(?is)^\s*select\b", s):
            return "ERROR: only SELECT statements are allowed."
        
        # Step 5: Automatic LIMIT injection
        if not re.search(r"\blimit\s+\d+\b", s, re.I) and not re.search(r"\bcount\(|\bgroup\s+by\b|\bsum\(|\bavg\(|\bmax\(|\bmin\(", s, re.I):
            s += " LIMIT 200"
        
        # Step 6: Safe SQL execution
        try:
            with engine.connect() as conn:
                result = conn.exec_driver_sql(s)
                rows = result.fetchall()
                cols = list(result.keys()) if result.keys() else []
                return {"columns": cols, "rows": [list(r) for r in rows]}
        except Exception as e:
            return f"ERROR: {e}"

    def _arun(self, *args, **kwargs):
        """Async version - not implemented."""
        raise NotImplementedError

def create_agent():
    """Create and configure the SQL agent with database schema context."""
    
    # Database schema inspection
    db = SQLDatabase.from_uri(DB_URL, include_tables=["customers","orders","order_items","products","refunds","payments"])
    schema_context = db.get_table_info()
    
    # System message with database schema and business context
    system = f"""You are a helpful business intelligence assistant for an e-commerce company.
    
You have access to a SQLite database with the following tables and can only execute READ-ONLY queries:

{schema_context}

Key Business Rules:
- Revenue = sum(quantity * unit_price_cents) - refunds.amount_cents
- All prices are stored in cents (divide by 100 for dollars)
- Customer regions: North, South, East, West
- Order statuses: pending, processing, shipped, delivered, cancelled
- Payment methods: credit_card, debit_card, paypal, bank_transfer

Always provide clear, business-friendly explanations of your findings.
When showing monetary values, convert from cents to dollars for readability.
"""
    
    # Initialize Gemini model
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
    
    # Create safe tool instance
    safe_tool = SafeSQLTool()
    
    # Create secure agent
    agent = initialize_agent(
        tools=[safe_tool],
        llm=llm,
        agent=AgentType.OPENAI_FUNCTIONS,
        verbose=False,  # Keep it clean for user interaction
        agent_kwargs={"system_message": SystemMessage(content=system)}
    )
    
    return agent

def display_menu():
    """Display the main menu options for users."""
    print("\n" + "="*60)
    print("🔍 DATABASE INSIGHTS MENU")
    print("="*60)
    print("1. 📊 Revenue Analysis")
    print("2. 👥 Customer Insights") 
    print("3. 📦 Product Performance")
    print("4. 📈 Sales Trends")
    print("5. 💰 Payment & Refund Analysis")
    print("6. 🌍 Regional Analysis")
    print("7. 💬 Ask Custom Question")
    print("8. ❓ Show Example Questions")
    print("9. 🚪 Exit")
    print("="*60)

def get_predefined_query(choice):
    """Return predefined queries based on user menu selection."""
    queries = {
        "1": "What is our total revenue this month and how does it compare to our average monthly revenue?",
        "2": "Show me our top 10 customers by total spending and their average order value.",
        "3": "Which products are our best sellers by quantity and revenue? Show top 10.",
        "4": "What are our sales trends over the last few weeks? Show weekly revenue totals.",
        "5": "What is our refund rate and which payment methods have the highest refund rates?",
        "6": "How do sales vary by customer region? Show revenue and customer count by region.",
    }
    return queries.get(choice, "")

def show_examples():
    """Show example questions users can ask."""
    print("\n" + "="*60)
    print("💡 EXAMPLE QUESTIONS YOU CAN ASK")
    print("="*60)
    print("• How many customers do we have in each region?")
    print("• What's our average order value?")
    print("• Which products have never been ordered?")
    print("• Show me customers who have made more than 5 orders")
    print("• What's the most popular payment method?")
    print("• Which day of the week do we get the most orders?")
    print("• Show me orders that were cancelled and why")
    print("• What's our customer retention rate?")
    print("• Which products generate the most revenue per unit?")
    print("• How many orders are still pending or processing?")
    print("="*60)

def main():
    """Main interactive loop for the insights application."""
    
    print("🤖 Welcome to the Interactive Database Insights Tool!")
    print("Powered by Google Gemini AI")
    print("\nInitializing secure connection to database...")
    
    try:
        # Create the agent
        agent = create_agent()
        print("✅ Connection established! Ready for your questions.")
        
        while True:
            display_menu()
            
            try:
                choice = input("\n👉 Select an option (1-9): ").strip()
                
                if choice == "9":
                    print("\n👋 Thank you for using the Database Insights Tool!")
                    print("Have a great day! 🌟")
                    break
                
                elif choice == "8":
                    show_examples()
                    input("\nPress Enter to continue...")
                    continue
                
                elif choice == "7":
                    print("\n💬 Ask your custom question about the database:")
                    print("(Type 'back' to return to menu)")
                    custom_query = input("❓ Your question: ").strip()
                    
                    if custom_query.lower() == 'back':
                        continue
                    
                    if not custom_query:
                        print("❌ Please enter a valid question.")
                        continue
                    
                    query = custom_query
                
                elif choice in ["1", "2", "3", "4", "5", "6"]:
                    query = get_predefined_query(choice)
                    print(f"\n🔍 Analyzing: {query}")
                
                else:
                    print("❌ Invalid option. Please select 1-9.")
                    continue
                
                # Execute the query
                print("\n⏳ Processing your request...")
                print("-" * 60)
                
                try:
                    result = agent.invoke({"input": query})
                    print("📋 RESULTS:")
                    print("-" * 60)
                    print(result["output"])
                    
                except Exception as e:
                    print(f"❌ Error processing your request: {e}")
                    print("💡 Try rephrasing your question or select a different option.")
                
                print("\n" + "-" * 60)
                input("Press Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                print("💡 Please try again.")
                input("Press Enter to continue...")
                
    except Exception as e:
        print(f"❌ Failed to initialize the database connection: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure your .env file contains GOOGLE_API_KEY")
        print("2. Verify the database file exists (run reset_db.py if needed)")
        print("3. Check your internet connection for API calls")
        sys.exit(1)

if __name__ == "__main__":
    main()
