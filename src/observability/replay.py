import json
from pathlib import Path
from typing import Optional, Dict
from ..config import Config
from ..strategies import STRATEGIES
from ..schemas import Problem

class Replayer:
    """回放工具 - 从trace重新运行"""
    
    def __init__(self):
        self.trace_dir = Config.TRACE_DIR
    
    def load_trace(self, trace_id: str) -> Optional[Dict]:
        """加载追踪数据"""
        for path in self.trace_dir.glob(f"*{trace_id}*.json"):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def replay(self, trace_id: str, strategy_name: str = None) -> Dict:
        """
        回放一个trace
        可选择使用不同策略
        """
        trace = self.load_trace(trace_id)
        if not trace:
            return {"error": f"Trace {trace_id} not found"}
        
        problem = Problem(
            id=trace["problem_id"],
            question=trace.get("question", "Unknown"),
            answer=trace.get("expected_answer", "Unknown")
        )
        
        # 使用指定策略或原策略
        if strategy_name and strategy_name in STRATEGIES:
            strategy = STRATEGIES[strategy_name]()
        else:
            strategy = STRATEGIES.get(trace["strategy"], STRATEGIES["react"])()
        
        # 重新运行
        result = strategy.solve(problem)
        
        return {
            "original": trace,
            "replay": {
                "answer": result.answer,
                "correct": result.correct,
                "latency_ms": result.latency_ms,
                "trace": result.trace
            },
            "strategy_used": strategy_name or trace["strategy"]
        }
    
    def compare(self, trace_id: str) -> Dict:
        """对比原始和重放结果"""
        replay_result = self.replay(trace_id)
        if "error" in replay_result:
            return replay_result
        
        original = replay_result["original"]
        replay = replay_result["replay"]
        
        return {
            "trace_id": trace_id,
            "original_correct": original["correct"],
            "replay_correct": replay["correct"],
            "same": original["correct"] == replay["correct"],
            "original_answer": original["answer"],
            "replay_answer": replay["answer"],
            "latency_diff": replay["latency_ms"] - original.get("latency_ms", 0)
        }