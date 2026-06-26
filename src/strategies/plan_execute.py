import re
import time
from ..config import Config
from ..schemas import Problem, Result, StrategyType
from ..utils import ollama_chat, check_answer
from ..prompts import Prompts
from .base import Strategy

class PlanExecuteStrategy(Strategy):
    """Plan-and-Execute: 先规划后执行"""
    
    def __init__(self):
        super().__init__(StrategyType.PLAN_EXECUTE)
        self.max_steps = 5
    
    def solve(self, problem: Problem) -> Result:
        start_time = time.time()
        
        # Phase 1: Plan
        plan = ollama_chat(Config.SOLVER_MODEL, Prompts.PLAN_SYSTEM, 
                          Prompts.PLAN_PROMPT.format(problem=problem.question))
        self._log("Plan", problem.question, plan)
        
        # 解析步骤
        steps = []
        for line in plan.split('\n'):
            line = line.strip()
            if line and re.match(r'^\d+\.', line):
                steps.append(line)
            elif line and line.startswith('-'):
                steps.append(line)
        steps = steps[:self.max_steps]
        
        # Phase 2: Execute
        context = ""
        for i, step in enumerate(steps, 1):
            result = ollama_chat(Config.SOLVER_MODEL, Prompts.EXECUTE_SYSTEM,
                               Prompts.EXECUTE_PROMPT.format(plan=plan, step=step))
            context += f"\nStep {i}: {step}\nResult: {result}\n"
            self._log(f"Execute_{i}", step, result)
        
        # Final synthesis
        final = ollama_chat(
            Config.SOLVER_MODEL,
            "Synthesize the final answer.",
            f"Problem: {problem.question}\nResults: {context}\nFinal Answer:"
        )
        
        if "Final Answer:" in final:
            answer = final.split("Final Answer:")[-1].strip()
        else:
            answer = final.strip()
        
        correct = check_answer(answer, problem.answer)
        
        return Result(
            problem_id=problem.id,
            strategy=self.name,
            answer=answer,
            correct=correct,
            trace=self.trace,
            latency_ms=(time.time() - start_time) * 1000
        )