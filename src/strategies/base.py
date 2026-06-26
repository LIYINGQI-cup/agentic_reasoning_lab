from abc import ABC, abstractmethod
from typing import List, Dict
from ..schemas import Problem, Result, StrategyType

class Strategy(ABC):
    """所有策略的共享接口"""
    
    def __init__(self, name: StrategyType):
        self.name = name
        self.trace: List[Dict] = []
    
    def _log(self, step: str, input_text: str = "", output_text: str = ""):
        """记录追踪事件"""
        self.trace.append({
            "step": step,
            "input": input_text[:300] if input_text else "",
            "output": output_text[:300] if output_text else ""
        })
    
    @abstractmethod
    def solve(self, problem: Problem) -> Result:
        """解决一个问题，返回结果和追踪"""
        pass
    
    def get_trace(self) -> List[Dict]:
        return self.trace
    
    def clear_trace(self):
        self.trace = []