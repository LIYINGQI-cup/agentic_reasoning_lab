import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data"
    TRACE_DIR = DATA_DIR / "traces"
    
    for d in [DATA_DIR, TRACE_DIR]:
        d.mkdir(parents=True, exist_ok=True)
    
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    SOLVER_MODEL = os.getenv("SOLVER_MODEL", "phi")
    JUDGE_MODEL = os.getenv("JUDGE_MODEL", "mistral")
    
    REACT_MAX_STEPS = 5
    SC_SAMPLES = 3
    TOT_DEPTH = 2          
    TOT_WIDTH = 2         
    
    NUM_PROBLEMS = 20      
    SEED = 42