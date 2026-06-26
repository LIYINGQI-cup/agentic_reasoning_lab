import re
import time
from ..config import Config
from ..schemas import Problem, Result, StrategyType
from ..utils import ollama_chat, check_answer
from ..prompts import Prompts
from .base import Strategy
from ..tools import Calculator

class ReActStrategy(Strategy):
    """ReAct: 思考-行动-观察循环"""
    
    def __init__(self):
        super().__init__(StrategyType.REACT)
        self.max_steps = Config.REACT_MAX_STEPS
        self.calculator = Calculator()
    
    def solve(self, problem: Problem) -> Result:
        start_time = time.time()
        history = ""
        answer = None
        
        self._log("Start", problem.question, "")
        
        for i in range(self.max_steps):
            prompt = Prompts.REACT_PROMPT.format(problem=problem.question, history=history)
            thought = ollama_chat(Config.SOLVER_MODEL, Prompts.REACT_SYSTEM, prompt)
            self._log(f"Step_{i+1}", prompt, thought)
            
            if "Final Answer:" in thought:
                answer = thought.split("Final Answer:")[-1].strip()
                break
            
            # 使用计算器工具
            if "calculator" in thought.lower() or "calculate" in thought.lower():
                nums = re.findall(r'\d+', thought)
                if nums:
                    result = self.calculator.evaluate("+".join(nums))
                    thought += f"\nObservation: {result}"
                    self._log(f"Tool_{i+1}", "calculator", str(result))
            
            history += f"\n{thought}\n"
            answer = thought
        
        correct = check_answer(answer or "", problem.answer)
        
        return Result(
            problem_id=problem.id,
            strategy=self.name,
            answer=answer or "No answer",
            correct=correct,
            trace=self.trace,
            latency_ms=(time.time() - start_time) * 1000
        )