import uuid
import sqlite3
import re
import logging
import pandas as pd
import plotly.io as pio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.responses import FileResponse

# Vanna 2.0 Imports for Visualization
from vanna.tools import VisualizeDataTool

# Internal imports
from vanna_setup import get_agent, SecureSqliteRunner 
from vanna.core.user import RequestContext

# -----------------------------
# LOGGING CONFIGURATION
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ClinicAI")

app = FastAPI()
agent = get_agent()
DB_NAME = "clinic.db"

# Initialize the Visualization Tool once
viz_tool = VisualizeDataTool()

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)

# -----------------------------
# SQL SECURITY & EXECUTION
# -----------------------------
def validate_sql(sql: str):
    sql_str = str(sql)
    sql_lower = sql_str.lower().strip()
    
    if not sql_lower.startswith("select"):
        raise HTTPException(status_code=400, detail="Only SELECT queries allowed.")
    
    forbidden = ["insert", "update", "delete", "drop", "alter", "exec", "grant", "revoke", "shutdown"]
    for word in forbidden:
        if re.search(rf"\b{word}\b", sql_lower):
            raise HTTPException(status_code=400, detail=f"Forbidden keyword: {word}")

# -----------------------------
# ROUTES
# -----------------------------
@app.get("/")
def root(): return {"message": "Clinic AI API is running 🚀"}

@app.get("/dashboard")
async def get_dashboard(): return FileResponse("index.html")

@app.post("/chat")
async def chat(req: ChatRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    logger.info(f"Request: {req.question}")
    SecureSqliteRunner.last_sql_run = None
    
    sql_query = None
    final_answer = ""
    chart_json = None 

    try:
        context = RequestContext(conversation_id=str(uuid.uuid4()))

        # 1. GENERATE SQL & TEXT
        async for component in agent.send_message(context, req.question):
            # Extract SQL from Rich Component
            rc = getattr(component, 'rich_component', None)
            if rc and rc.type.name == "SQL_CODE":
                sql_query = rc.props.get('sql')

            # Extract Text from Simple Component
            sc = getattr(component, 'simple_component', None)
            if sc:
                text_content = sc.text
                # Filter out system messages
                if text_content.strip() and "Results saved" not in text_content:
                    final_answer = text_content

        # Fallback to the runner's last recorded SQL if streaming missed it
        if not sql_query:
            sql_query = SecureSqliteRunner.last_sql_run

        # 2. DATA PROCESSING & VISUALIZATION (Vanna 2.0 Compliant)
        if sql_query:
            try:
                validate_sql(sql_query)
                
                with sqlite3.connect(DB_NAME) as conn:
                    df = pd.read_sql_query(str(sql_query), conn)

                if not df.empty:
                    # Logic to decide if we should chart
                    has_numeric = any(pd.api.types.is_numeric_dtype(df[col]) for col in df.columns)
                    
                    if len(df) > 1 and has_numeric:
                        logger.info("Generating Chart using Vanna 2.0 Tools...")
                        
                        # Use the viz_tool directly, passing the agent's LLM
                        plotly_code = viz_tool.generate_plotly_code(
                            question=req.question, 
                            sql=sql_query, 
                            df=df, 
                            llm_service=agent.llm_service
                        )
                        
                        # Execute code to get Figure
                        fig = viz_tool.get_plotly_figure(plotly_code=plotly_code, df=df)
                        chart_json = pio.to_json(fig)
                    
                    # Ensure we have a text response
                    if not final_answer or "retrieved" in final_answer:
                        final_answer = f"I found {len(df)} matching records."
                else:
                    final_answer = "The query returned no results."

            except Exception as e:
                logger.error(f"Execution Error: {e}")
                final_answer = f"Logic found, but execution failed: {str(e)}"

        return {
            "message": final_answer or "I've processed your request.",
            "sql_query": str(sql_query) if sql_query else "-- No SQL generated",
            "chart_json": chart_json
        }

    except Exception as e:
        logger.error(f"System Error: {e}")
        return {"message": "Internal System Error.", "sql_query": None}

@app.get("/health")
async def health_check():
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail="Database disconnected")