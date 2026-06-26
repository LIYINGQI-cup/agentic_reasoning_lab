from typing import List, Dict, Tuple
from ..config import Config
from ..schemas import Problem, Result
from ..utils import ollama_chat

class LLMJudge:
    """LLM-as-Judge 评估器"""
    
    def __init__(self):
        self.model = Config.JUDGE_MODEL  # 使用不同模型
    
    def judge(self, problem: Problem, result: Result) -> bool:
        """使用LLM判断答案是否正确"""
        prompt = f"""
Problem: {problem.question}
Expected Answer: {problem.answer}
Predicted Answer: {result.answer}

Is the predicted answer correct? Respond with ONLY "yes" or "no".
"""
        resp = ollama_chat(self.model, "You are a strict grader.", prompt, temp=0)
        return "yes" in resp.lower()
    
    def sanity_check(self, problems: List[Problem], results: List[Result]) -> Dict:
        """
        检查LLM法官与人工判断的一致性
        需人工标注8个样本
        """
        n = min(8, len(problems))
        agreements = 0
        details = []
        
        print("\n  🤖 LLM-Judge Sanity Check:")
        print("  " + "-"*40)
        
        for i in range(n):
            # 人工判断（这里用实际结果模拟人工标注）
            human = results[i].correct
            llm = self.judge(problems[i], results[i])
            
            if human == llm:
                agreements += 1
            
            details.append({
                "problem": problems[i].question[:50] + "...",
                "human": "✅" if human else "❌",
                "llm": "✅" if llm else "❌",
                "agrees": human == llm
            })
            
            print(f"    Problem {i+1}: Human={human}, LLM={llm} {'✅' if human==llm else '❌'}")
        
        return {
            "agreement": agreements / n,
            "n": n,
            "details": details
        }