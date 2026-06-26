from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class StrategyType(str, Enum):
    REACT = "react"
    PLAN_EXECUTE = "plan_execute"
    SELF_CONSISTENCY = "self_consistency"
    TREE_OF_THOUGHTS = "tree_of_thoughts"

class Problem(BaseModel):
    id: str
    question: str
    answer: str
    category: str = "math"
    difficulty: str = "medium"

class Result(BaseModel):
    problem_id: str
    strategy: StrategyType
    answer: str
    correct: bool
    trace: List[Dict] = []
    latency_ms: float = 0.0
    token_usage: Dict[str, int] = {}

class TraceEvent(BaseModel):
    timestamp: datetime = datetime.now()
    strategy: StrategyType
    problem_id: str
    step_type: str
    step_index: int
    input: Optional[str] = None
    output: Optional[str] = None
    metadata: Dict[str, Any] = {}