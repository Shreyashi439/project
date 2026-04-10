import uuid
import sqlite3
import re
import logging
import pandas as pd
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.responses import FileResponse

# Internal imports (Ensuring these match your file structure)
from vanna_setup import get_agent, SecureSqliteRunner 
from vanna.core.user import RequestContext

# -----------------------------
# LOGGING CONFIGURATION
# -----------------------------
# Standardizing logging to match the format used in vanna_setup.py
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger("ClinicAI_API")

app = FastAPI(title="Clinic AI Backend")
agent = get_agent()
DB_NAME = "clinic.db"

# -----------------------------
# MODELS
# -----------------------------
class ChatRequest(BaseModel):
    """Schema for incoming user questions via POST /chat"""
    question: str = Field(..., min_length=1, max_length=500)

# -----------------------------
# SQL SECURITY & EXECUTION
# -----------------------------
def validate_sql(sql: str):
    """
    Redundant safety layer: Validates SQL string for unauthorized keywords 
    even if it bypassed the agent's runner.
    """
    sql_str = str(sql)
    sql_lower = sql_str.lower().strip()
    
    # Strictly allow only data retrieval
    if not sql_lower.startswith("select"):
        logger.warning(f"Validation Failure: Non-SELECT attempted -> {sql_str[:50]}")
        raise HTTPException(status_code=400, detail="Only SELECT queries allowed.")
    
    forbidden = ["insert", "update", "delete", "drop", "alter", "exec", "grant", "revoke", "shutdown", "xp_", "sp_"]
    for word in forbidden:
        if re.search(rf"\b{word}\b", sql_lower):
            logger.warning(f"Validation Failure: Forbidden keyword '{word}' detected.")
            raise HTTPException(status_code=400, detail=f"Forbidden keyword: {word}")

# -----------------------------
# ROUTES
# -----------------------------
@app.get("/")
def root(): 
    return {"message": "Clinic AI API is running 🚀"}

@app.get("/dashboard")
async def get_dashboard(): 
    """Serves the static frontend index page"""
    return FileResponse("index.html")




@app.post("/chat")
async def chat(req: ChatRequest):
    """
    Primary endpoint: Handles natural language to SQL conversion, 
    executes queries, and returns formatted data.
    """
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    logger.info(f"Incoming Chat Request: {req.question}")
    
    # Reset tracking for the current request
    SecureSqliteRunner.last_sql_run = None
    sql_query = None
    final_answer = ""
    chart_json = None   # <--- ADD THIS
    chart_type = None

    try:
        # Create a unique context for this specific session
        context = RequestContext(conversation_id=str(uuid.uuid4()))

        # 1. GENERATE SQL & TEXT VIA STREAMING
        # We iterate through agent components to extract the generated SQL and text response
        async for component in agent.send_message(context, req.question):
            # Extract SQL if component type matches
            rc = getattr(component, 'rich_component', None)
            if rc and rc.type.name == "SQL_CODE":
                sql_query = getattr(rc, 'sql', None) or rc.props.get('sql')
            
            # Capture Chart (The refinement)
            
            if rc.type.name == "CHART":
                chart_json = getattr(rc, 'chart_json', None)
                chart_type = getattr(rc, 'chart_type', 'bar')

            # Extract Text for the user's natural language answer
            sc = getattr(component, 'simple_component', None)
            if sc:
                text_content = sc.text
                # Ignore system-level success messages
                if text_content.strip() and "Results saved" not in text_content:
                    final_answer = text_content

        # Fallback: If streaming didn't catch the SQL string, pull it from the Secure Runner
        if not sql_query:
            sql_query = SecureSqliteRunner.last_sql_run

        # 2. DATA PROCESSING & VALIDATION
        rows, columns = [], []
        if sql_query:
            validate_sql(sql_query) # Security check
            
            with sqlite3.connect(DB_NAME) as conn:
                logger.info(f"Querying Database with: {sql_query}")
                df = pd.read_sql_query(str(sql_query), conn)
                columns = df.columns.tolist()
                rows = df.values.tolist()         
            
        
        # 3. STRUCTURED SUCCESS RETURN
        # Returns format compliant with expected frontend dashboard structure
        return {
            "message": final_answer or "Here are your results:",
            "sql_query": str(sql_query) if sql_query else None,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "chart": chart_json,      
            "chart_type": chart_type  
        }

    except Exception as e:
        logger.exception(f"SYSTEM ERROR during /chat: {str(e)}") 
        
        return {
            "message": f"⚠️ Error: {str(e)}", 
            "sql_query": str(sql_query) if sql_query else "SQL generation failed",
            "columns": [],
            "rows": [],
            "row_count": 0,
            "chart": None,
            "chart_type": None
        }

@app.get("/health")
async def health_check():
    """Diagnostic endpoint to verify DB connection and Agent status"""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("SELECT 1")
        
        # Calculate memory items for performance/usage tracking
        try:
            count = len(agent.agent_memory.get_all_tool_usages())
        except Exception:
            count = 0 
            
        return {
            "status": "ok", 
            "database": "connected", 
            "agent_memory_items": count
        }
    except Exception as e:
        logger.error(f"Health Check Failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Health check failed")