import re
import time
from collections import Counter
from ..config import Config
from ..schemas import Problem, Result, StrategyType
from ..utils import ollama_chat, check_answer
from ..prompts import Prompts
from .base import Strategy

class SelfConsistencyStrategy(Strategy):
    """Self-Consistency: 多次采样+多数投票"""
    
    def __init__(self):
        super().__init__(StrategyType.SELF_CONSISTENCY)
        self.samples = Config.SC_SAMPLES
    
    def solve(self, problem: Problem) -> Result:
        start_time = time.time()
        answers = []
        
        for i in range(self.samples):
            response = ollama_chat(Config.SOLVER_MODEL, Prompts.SC_SYSTEM,
                                  Prompts.SC_PROMPT.format(problem=problem.question))
            
            if "Final Answer:" in response:
                ans = response.split("Final Answer:")[-1].strip()
            else:
                ans = response.strip()
            
            answers.append(ans)
            self._log(f"Sample_{i+1}", problem.question, ans)
        
        # 多数投票（优先数值）
        nums = []
        for a in answers:
            num = re.search(r'-?\d+\.?\d*', a)
            if num:
                try:
                    nums.append(float(num.group()))
                except:
                    pass
        
        if nums:
            final = str(Counter(nums).most_common(1)[0][0])
        else:
            final = Counter(answers).most_common(1)[0][0]
        
        correct = check_answer(final, problem.answer)
        self._log("Vote", f"Votes: {answers}", f"Final: {final}")
        
        return Result(
            problem_id=problem.id,
            strategy=self.name,
            answer=final,
            correct=correct,
            trace=self.trace,
            latency_ms=(time.time() - start_time) * 1000
        )