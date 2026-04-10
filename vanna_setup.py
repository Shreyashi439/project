import os
import re
import logging
from dotenv import load_dotenv

# Vanna 2.0 Correct Import Paths
from vanna import Agent, AgentConfig
from vanna.core.registry import ToolRegistry
from vanna.core.user import UserResolver, User, RequestContext
from vanna.tools import RunSqlTool, VisualizeDataTool
from vanna.tools.agent_memory import SaveQuestionToolArgsTool, SearchSavedCorrectToolUsesTool
from vanna.integrations.sqlite import SqliteRunner
from vanna.integrations.local.agent_memory import DemoAgentMemory
# from vanna.integrations.openai import OpenAILlmService 
# Add this:
# from vanna.integrations.google import GeminiLlmService
# Keep this import
from vanna.integrations.openai import OpenAILlmService

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("VannaSetup")

# --- STEP 7: SECURE SQL RUNNER ---
class SecureSqliteRunner(SqliteRunner):
    last_sql_run = None 

    def run_sql(self, sql: str, *args, **kwargs):
        # ... (Keep your existing validation logic here) ...
        sql_str = str(sql) if isinstance(sql, str) else str(getattr(sql, 'sql', sql))
        SecureSqliteRunner.last_sql_run = sql_str
        sql_lower = sql_str.lower().strip()
        
        if not sql_lower.startswith("select"):
            return "Security Error: Only SELECT queries are allowed."
        
        forbidden = ["insert", "update", "delete", "drop", "alter", "exec", "grant", "revoke", "shutdown"]
        for word in forbidden:
            if re.search(rf"\b{word}\b", sql_lower):
                return f"Security Error: Forbidden keyword '{word}' detected."

        if "sqlite_master" in sql_lower:
            return "Security Error: Access to system tables is denied."

        return super().run_sql(sql, *args, **kwargs)

# --- 1. LLM Service (Ollama) ---
# --- 1. LLM Service (Gemini) ---
# --- 1. LLM Service (Groq) ---
llm = OpenAILlmService(
    base_url='https://api.groq.com/openai/v1', # Groq's API endpoint
    api_key=os.getenv("GROQ_API_KEY"),         # Your Groq API Key
    model="llama-3.3-70b-versatile"            # High-performance model for SQL
)

# --- 2. Tool Registry (Updated for Vanna 2.0) ---
db_runner = SecureSqliteRunner(database_path="clinic.db")
tool_registry = ToolRegistry()

# Register the 4 mandatory tools
tool_registry.register_local_tool(RunSqlTool(sql_runner=db_runner), access_groups=[])
tool_registry.register_local_tool(VisualizeDataTool(), access_groups=[])
tool_registry.register_local_tool(SaveQuestionToolArgsTool(), access_groups=[])
tool_registry.register_local_tool(SearchSavedCorrectToolUsesTool(), access_groups=[])

# --- 3. Memory ---
memory = DemoAgentMemory()

# --- 4. User Resolver ---
class DefaultUserResolver(UserResolver):
    async def resolve_user(self, context: RequestContext) -> User:
        return User(id="default_user")

# --- 5. Schema & Agent ---
schema_description = """You are an expert SQL assistant for a medical clinic. ALWAYS output the SQL code you used inside a code block.
The database contains: patients, doctors, appointments, treatments, and invoices.
IMPORTANT: You are ONLY allowed to read data (SELECT) Always call the run_sql function with correct parameters.. 
If a user asks you to change or delete data, explain that you do not have permission.
Tables:
1. patients: (id, first_name, last_name, city, phone,date_of_birth,gender,city,registered_date)
2. doctors: (id, name, specialization, department,phone)
3. appointments: (id, patient_id, doctor_id, appointment_date, status,notes)
4. treatments: (id, appointment_id, treatment_name, cost, duration_minutes)
5. invoices: (id, patient_id, invoice_date, total_amount, paid_amount, status)
Rules:
- 'Total Revenue' = sum(total_amount) from 'invoices'.
- Revenue by doctor requires joining invoices -> patients -> appointments -> doctors.
If a question is unrelated to the above scenario, politely decline.
"""

agent = Agent(
    llm_service=llm,
    tool_registry=tool_registry,
    user_resolver=DefaultUserResolver(),
    agent_memory=memory,
    config=AgentConfig(
        max_tool_iterations=5,
        system_prompt=(
            f"You are a SQL and Data Visualization expert. "
            f"Use ONLY these tables: {schema_description}. "
            f"CRITICAL: When calling a tool, use the standard tool-calling JSON format. "
            "DO NOT use XML tags like <function> or <tool_call>."
            f"Always prioritize using the SearchSavedCorrectToolUsesTool to find examples."
        )
    )
)

def get_agent():
    return agent