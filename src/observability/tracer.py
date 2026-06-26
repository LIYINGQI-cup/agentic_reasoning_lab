import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
from ..config import Config
from ..schemas import Result

class Tracer:
    """结构化追踪器"""
    
    def __init__(self):
        self.trace_dir = Config.TRACE_DIR
        self.session = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def save(self, result: Result) -> str:
        """保存追踪数据"""
        trace_data = {
            "problem_id": result.problem_id,
            "strategy": result.strategy.value if hasattr(result.strategy, 'value') else str(result.strategy),
            "answer": result.answer,
            "correct": result.correct,
            "latency_ms": result.latency_ms,
            "trace": result.trace,
            "timestamp": datetime.now().isoformat()
        }
        
        name = f"{self.session}_{result.problem_id}_{result.strategy.value}.json"
        path = self.trace_dir / name
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(trace_data, f, ensure_ascii=False, indent=2)
        
        return str(path)
    
    def list_traces(self) -> List[Dict]:
        """列出所有追踪"""
        traces = []
        for path in self.trace_dir.glob("*.json"):
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                traces.append({
                    "file": path.name,
                    "problem": data.get("problem_id", "unknown"),
                    "strategy": data.get("strategy", "unknown"),
                    "correct": data.get("correct", False),
                    "latency": data.get("latency_ms", 0)
                })
        return traces