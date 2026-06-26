import re
import time
from typing import List, Dict
from ..config import Config
from ..schemas import Problem, Result, StrategyType
from ..utils import ollama_chat, check_answer
from ..prompts import Prompts
from .base import Strategy

class TreeOfThoughtsStrategy(Strategy):
    """Tree-of-Thoughts: 分支探索+评分搜索"""
    
    def __init__(self):
        super().__init__(StrategyType.TREE_OF_THOUGHTS)
        self.depth = Config.TOT_DEPTH
        self.width = Config.TOT_WIDTH
        self.tree: List[Dict] = []
    
    def solve(self, problem: Problem) -> Result:
        start_time = time.time()
        self.tree = []
        
        beam = [("", 0.5)]
        
        for depth in range(self.depth):
            new_beam = []
            for path, score in beam:
                prompt = Prompts.TOT_PROMPT.format(
                    problem=problem.question,
                    path=path or "Start from scratch",
                    num=self.width
                )
                branches_text = ollama_chat(Config.SOLVER_MODEL, Prompts.TOT_SYSTEM, prompt)
                
                branches = []
                for line in branches_text.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('Here are'):
                        if re.match(r'^\d+\.', line):
                            line = re.sub(r'^\d+\.', '', line).strip()
                        if line:
                            branches.append(line)
                branches = branches[:self.width]
                
                for branch in branches:
                    score_prompt = Prompts.TOT_EVAL.format(
                        problem=problem.question, solution=branch
                    )
                    score_resp = ollama_chat(Config.SOLVER_MODEL, "Evaluate.", score_prompt, temp=0.1)
                    
                    try:
                        score_num = float(re.search(r'\d+', score_resp).group()) / 10.0
                    except:
                        score_num = 0.5
                    
                    new_beam.append((branch, score_num))
                    self.tree.append({
                        "depth": depth,
                        "parent": path[:100] if path else "root",
                        "branch": branch[:100],
                        "score": score_num
                    })
                    self._log(f"Branch_d{depth}", path[:50], branch[:50])
            
            beam = sorted(new_beam, key=lambda x: x[1], reverse=True)[:self.width]
            self._log(f"Beam_d{depth}", 
                     f"Beam: {len(beam)} paths", 
                     f"Best: {beam[0][0][:50]}... (score: {beam[0][1]:.2f})")
        
        # 最终答案
        final = beam[0][0] if beam else ""
        if "Answer:" in final:
            answer = final.split("Answer:")[-1].strip()
        else:
            answer = final
        
        correct = check_answer(answer, problem.answer)
        
        self._log("TreeSummary", 
                 f"Total branches: {len(self.tree)}, Depth: {self.depth}", 
                 f"Best score: {beam[0][1] if beam else 0:.2f}")
        
        return Result(
            problem_id=problem.id,
            strategy=self.name,
            answer=answer or "No answer",
            correct=correct,
            trace=self.trace,
            latency_ms=(time.time() - start_time) * 1000
        )
    
    def get_tree(self) -> List[Dict]:
        """获取树结构"""
        return self.tree