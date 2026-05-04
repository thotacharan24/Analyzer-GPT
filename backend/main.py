from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
import base64
import io
import re
from pathlib import Path
from typing import Optional

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .utils.file_handler import get_metadata, get_summary
from .executor.run_code import execute_code

# Configuration
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
DATA_FILE = UPLOAD_DIR / "current_data.csv"

# Global data storage
data_df: Optional[pd.DataFrame] = None
data_summary: Optional[str] = None

# FastAPI app setup
app = FastAPI(title="Analyzer GPT API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Request/Response Models
# ============================================================================

class QuestionRequest(BaseModel):
    question: str

class CodeRequest(BaseModel):
    code: str

# ============================================================================
# Health Check
# ============================================================================

@app.get("/")
def read_root():
    return {
        "message": "Analyzer GPT API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "data_loaded": data_df is not None,
        "data_file_exists": DATA_FILE.exists()
    }

# ============================================================================
# File Upload Endpoint
# ============================================================================

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload and process a CSV file.
    - Validates file extension
    - Saves to disk
    - Loads into pandas DataFrame
    - Returns metadata
    """
    global data_df, data_summary
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # Parse CSV
        df = pd.read_csv(io.BytesIO(content))
        
        # Validate dataframe
        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="CSV file is empty"
            )
        
        # Save to disk
        df.to_csv(DATA_FILE, index=False)
        
        # Store in memory
        data_df = df
        data_summary = json.dumps(get_summary(data_df), indent=2)
        
        # Return metadata
        metadata = get_metadata(data_df)
        return {
            "status": "success",
            "message": f"Uploaded {file.filename}",
            "columns": metadata.get("columns", []),
            "rows": metadata.get("rows", 0),
            "missing": metadata.get("missing", {}),
            "dtypes": metadata.get("dtypes", {})
        }
        
    except pd.errors.ParserError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid CSV format: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process CSV: {str(e)}"
        )

# ============================================================================
# Analysis Endpoints (Mock - No OpenAI)
# ============================================================================

def generate_mock_insights(question: str, df: pd.DataFrame) -> str:
    """Generate insights using pandas analysis instead of OpenAI."""
    insights = []
    
    # Basic statistics
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    
    if numeric_cols:
        col = numeric_cols[0]
        mean_val = df[col].mean()
        median_val = df[col].median()
        std_val = df[col].std()
        
        insights.append(f"**Dataset Overview:**")
        insights.append(f"- Column analyzed: {col}")
        insights.append(f"- Mean: {mean_val:.2f}")
        insights.append(f"- Median: {median_val:.2f}")
        insights.append(f"- Std Dev: {std_val:.2f}")
    
    # Missing values analysis
    missing = df.isnull().sum().sum()
    if missing > 0:
        insights.append(f"\n**Data Quality:**")
        insights.append(f"- Missing values: {missing}")
    
    # Question-based analysis
    if "what if" in question.lower():
        insights.append(f"\n**Scenario Analysis:**")
        insights.append(f"- Type: What-if scenario")
        insights.append(f"- Ready for simulation")
    
    if numeric_cols:
        insights.append(f"\n**Key Recommendations:**")
        insights.append(f"- Focus on {numeric_cols[0]} for optimization")
        insights.append(f"- Monitor trends over time")
    
    return "\n".join(insights) if insights else "Analysis complete"

def generate_mock_critic(insights: str, df: pd.DataFrame) -> str:
    """Generate critical feedback on the analysis."""
    feedback = []
    
    feedback.append("**Critical Review:**")
    feedback.append(f"- Dataset size: {len(df)} records")
    feedback.append(f"- Features analyzed: {len(df.columns)}")
    
    missing_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100 if len(df) > 0 else 0
    if missing_pct > 0:
        feedback.append(f"- Data completeness: {100-missing_pct:.1f}%")
    
    feedback.append(f"- Recommendation: Validate with domain experts")
    
    return "\n".join(feedback)

def generate_mock_strategy(insights: str, critic: str, question: str, df: pd.DataFrame) -> str:
    """Generate actionable strategy based on analysis."""
    strategy = []
    
    strategy.append("**Strategic Action Plan:**")
    strategy.append(f"\n1. Immediate Actions:")
    strategy.append(f"   - Review data quality issues")
    strategy.append(f"   - Validate assumptions")
    
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    if numeric_cols:
        strategy.append(f"\n2. Priority Metrics:")
        strategy.append(f"   - Primary KPI: {numeric_cols[0]}")
        strategy.append(f"   - Set baseline and targets")
    
    strategy.append(f"\n3. Next Steps:")
    strategy.append(f"   - Collect more data")
    strategy.append(f"   - Run analysis weekly")
    strategy.append(f"   - Document findings")
    
    return "\n".join(strategy)

@app.post("/analyze")
async def analyze(request: QuestionRequest):
    """
    Analyze uploaded data with a question.
    Returns insights, criticism, strategy, and chart.
    """
    global data_df, data_summary
    
    if data_df is None:
        raise HTTPException(
            status_code=400,
            detail="No data uploaded. Please upload a CSV first."
        )
    
    try:
        question = request.question
        
        # Handle what-if scenarios
        simulated_df = data_df.copy()
        simulation_note = None
        
        if "what if" in question.lower():
            simulated_df, simulation_note = simulate_what_if(question, data_df)
        
        # Generate chart
        chart_image = create_chart_image(simulated_df)
        
        # Generate analysis (mock - no OpenAI)
        insights = generate_mock_insights(question, simulated_df)
        critic = generate_mock_critic(insights, simulated_df)
        strategy = generate_mock_strategy(insights, critic, question, simulated_df)
        
        # Build response
        response = {
            "status": "success",
            "insights": insights,
            "critic": critic,
            "strategy": strategy,
            "chart_image": chart_image,
        }
        
        if simulation_note:
            response["simulation"] = simulation_note
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

@app.post("/analyze-data")
async def analyze_data(request: QuestionRequest):
    """
    Advanced data analysis endpoint.
    Processes question and returns structured insights.
    """
    global data_df
    
    if data_df is None:
        raise HTTPException(
            status_code=400,
            detail="No data uploaded"
        )
    
    try:
        question = request.question
        
        # Extract numeric columns for analysis
        numeric_cols = data_df.select_dtypes(include=['number']).columns.tolist()
        
        if not numeric_cols:
            return {
                "status": "warning",
                "message": "No numeric columns found in dataset",
                "columns": list(data_df.columns),
                "dtypes": data_df.dtypes.astype(str).to_dict()
            }
        
        # Perform statistical analysis
        analysis = {}
        for col in numeric_cols[:5]:
            analysis[col] = {
                "mean": float(data_df[col].mean()),
                "median": float(data_df[col].median()),
                "std": float(data_df[col].std()),
                "min": float(data_df[col].min()),
                "max": float(data_df[col].max()),
                "count": int(data_df[col].count()),
                "missing": int(data_df[col].isnull().sum())
            }
        
        # Generate chart data
        chart_image = create_chart_image(data_df)
        
        return {
            "status": "success",
            "question": question,
            "analysis": analysis,
            "chart_image": chart_image,
            "summary": {
                "rows": len(data_df),
                "columns": len(data_df.columns),
                "numeric_columns": numeric_cols
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Data analysis failed: {str(e)}"
        )

@app.post("/execute-code")
async def execute_code_endpoint(request: CodeRequest):
    """
    Execute custom Python code on the dataset.
    """
    global data_df
    
    if data_df is None:
        raise HTTPException(
            status_code=400,
            detail="No data uploaded"
        )
    
    try:
        output = execute_code(request.code)
        return {
            "status": "success",
            "output": output
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Code execution failed: {str(e)}"
        )

# ============================================================================
# Helper Functions
# ============================================================================

def simulate_what_if(question: str, df: pd.DataFrame):
    """
    Parse what-if question and simulate scenario.
    Example: "What if we increase sales by 20%?"
    """
    numeric_columns = df.select_dtypes(include='number').columns.tolist()
    
    if not numeric_columns:
        return None, None
    
    lower = question.lower()
    percent_match = re.search(r"(increase|decrease).*?(\d+(?:\.\d+)?)\s*%", lower)
    
    if not percent_match:
        return None, None
    
    direction = percent_match.group(1)
    amount = float(percent_match.group(2))
    factor = 1 + amount / 100 if direction == "increase" else 1 - amount / 100
    factor = max(factor, 0)
    
    selected_column = None
    for col in numeric_columns:
        if col.lower() in lower:
            selected_column = col
            break
    
    simulated_df = df.copy()
    
    if selected_column:
        simulated_df[selected_column] = simulated_df[selected_column] * factor
        target = selected_column
    else:
        simulated_df[numeric_columns] = simulated_df[numeric_columns].apply(lambda x: x * factor)
        target = "all numeric columns"
    
    note = f"Simulated a {direction} of {amount}% on {target}."
    return simulated_df, note

def create_chart_image(df: pd.DataFrame) -> Optional[str]:
    """
    Create a line chart from the first numeric column and return as base64 PNG.
    """
    if df.empty:
        return None
    
    numeric_columns = df.select_dtypes(include='number').columns.tolist()
    
    if not numeric_columns:
        return None
    
    try:
        x_column = next((c for c in df.columns if c not in numeric_columns), None)
        y_column = numeric_columns[0]
        
        if x_column is None and len(numeric_columns) > 1:
            x_column = numeric_columns[1]
        
        if x_column is None:
            x_values = df.index
            x_label = "Index"
        else:
            x_values = df[x_column]
            x_label = x_column
        
        plt.figure(figsize=(10, 5))
        plt.plot(x_values, df[y_column], marker='o', linewidth=2, markersize=6, color='#2E86AB')
        plt.title(f"{y_column} Trend Analysis", fontsize=14, fontweight='bold')
        plt.xlabel(x_label, fontsize=12)
        plt.ylabel(y_column, fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        plt.close()
        
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        
        return image_base64
        
    except Exception as e:
        print(f"Chart creation error: {e}")
        return None

# ============================================================================
# Startup/Shutdown
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Load existing data on startup."""
    global data_df, data_summary
    
    if DATA_FILE.exists():
        try:
            data_df = pd.read_csv(DATA_FILE)
            data_summary = json.dumps(get_summary(data_df), indent=2)
            print(f"✓ Loaded existing data from {DATA_FILE}")
        except Exception as e:
            print(f"✗ Failed to load existing data: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("✓ API shutdown")
