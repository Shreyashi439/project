import os
import re
import logging
import sys
from typing import Any
from dotenv import load_dotenv

# Vanna 2.0 Imports
from vanna import Agent, AgentConfig
from vanna.core.registry import ToolRegistry
from vanna.core.user import UserResolver, User, RequestContext
from vanna.tools import RunSqlTool
from vanna.tools.agent_memory import SaveQuestionToolArgsTool, SearchSavedCorrectToolUsesTool
from vanna.integrations.sqlite import SqliteRunner
from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.tools import RunSqlTool, VisualizeDataTool # Add this
from vanna.integrations.openai import OpenAILlmService

# --- CONFIGURATION & LOGGING ---
load_dotenv()

# Structured Logging Setup: Provides timestamped, named, and leveled logs for debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger("VannaClinicAgent")

# --- STEP 1: SECURE SQL RUNNER ---
class SecureSqliteRunner(SqliteRunner):
    """
    A custom SQLite runner that inspects SQL queries for security risks 
    before execution, enforcing a Read-Only (SELECT) policy.
    """
    last_sql_run = None 

    def run_sql(self, sql: Any, *args, **kwargs):
        # Normalize input: Extract SQL string regardless of how it's passed
        sql_str = str(sql) if isinstance(sql, str) else str(getattr(sql, 'sql', sql))
        SecureSqliteRunner.last_sql_run = sql_str
        
        sql_lower = sql_str.lower().strip()
        
        # 1. Enforce SELECT-only: Prevents DML/DDL operations
        if not sql_lower.startswith("select"):
            logger.warning(f"BLOCKED: Non-SELECT query attempted: {sql_str[:50]}...")
            return "Security Error: Only SELECT queries are allowed."
        
        # 2. Keyword Blacklist: Regex check for forbidden SQL keywords within the query
        forbidden = ["insert", "update", "delete", "drop", "alter", "exec", "grant", "revoke", "shutdown", "xp_", "sp_"]
        for word in forbidden:
            if re.search(rf"\b{word}\b", sql_lower):
                logger.warning(f"BLOCKED: Forbidden keyword '{word}' detected.")
                return f"Security Error: Forbidden keyword '{word}' detected."

        # 3. System Table Protection: Prevent schema exploration of sqlite_master
        if "sqlite_master" in sql_lower:
            logger.warning("BLOCKED: Attempt to access sqlite_master.")
            return "Security Error: Access to system tables is denied."

        logger.info(f"EXECUTING SQL: {sql_str}")
        return super().run_sql(sql, *args, **kwargs)


# --- STEP 2: AGENT FACTORY ---
def get_agent() -> Agent:
    """
    Initializes and returns the Vanna Agent with configured LLM, 
    Memory, and Security Tools.
    """
    try:
        # Check for critical API key
        if not os.getenv("GROQ_API_KEY"):
            raise ValueError("GROQ_API_KEY is missing from environment variables.")

        # --- 1. LLM Service (Groq) ---
        # Configured to use Llama 3.3 for high reasoning capabilities
        llm = OpenAILlmService(
            base_url='https://api.groq.com/openai/v1',
            api_key=os.getenv("GROQ_API_KEY"),
            model="llama-3.3-70b-versatile"
        )

        # --- 2. Tool Registry ---
        # Links the Secure Runner to the Agent's toolset
        db_runner = SecureSqliteRunner(database_path="clinic.db")
        tool_registry = ToolRegistry()

        # Register tools with empty access groups (public within the app scope)
        tool_registry.register_local_tool(RunSqlTool(sql_runner=db_runner), access_groups=[])
        tool_registry.register_local_tool(SaveQuestionToolArgsTool(), access_groups=[])
        tool_registry.register_local_tool(VisualizeDataTool(), access_groups=[])
        tool_registry.register_local_tool(SearchSavedCorrectToolUsesTool(), access_groups=[])

        # --- 3. Memory & User Resolution ---
        memory = DemoAgentMemory()

        class DefaultUserResolver(UserResolver):
            async def resolve_user(self, context: RequestContext) -> User:
                return User(id="default_user")

        # --- 4. Schema Definition ---
        # This provides the 'world view' for the LLM
        schema_description = """
        You are an expert SQL Lite assistant for a medical clinic. ALWAYS output the SQL code you used inside a code block.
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

        # --- 5. Agent Initialization ---
        logger.info("Initializing Vanna Agent...")
        agent = Agent(
            llm_service=llm,
            tool_registry=tool_registry,
            user_resolver=DefaultUserResolver(),
            agent_memory=memory,
            config=AgentConfig(
                max_tool_iterations=10,
                system_prompt=(
                    f"You are a strict SQL Lite expert. "
                    f"Use ONLY these tables: {schema_description}. "
                    f"CRITICAL: When calling a tool, use the standard tool-calling JSON format. "
                    "DO NOT use XML tags like <function> or <tool_call>."
                    f"Always prioritize using the SearchSavedCorrectToolUsesTool to find examples."
                    # Add this to your AgentConfig system_prompt:
                    f"Whenever the user asks for data that can be grouped (like counts or totals), always call the VisualizeDataTool to provide a Plotly chart."
                    
                )
            )
        )
        
        logger.info("Agent initialized successfully.")
        return agent

    except Exception as e:
        logger.error(f"Failed to initialize Agent: {str(e)}")
        raise

# Example Usage:
# vanna_agent = get_agent()




    




            