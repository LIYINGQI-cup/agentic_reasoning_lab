import numpy as np
from scipy import stats
from typing import List, Dict, Tuple
from ..schemas import Result

class Metrics:
    """评估指标"""
    
    @staticmethod
    def accuracy(results: List[Result]) -> float:
        if not results:
            return 0.0
        return sum(1 for r in results if r.correct) / len(results)
    
    @staticmethod
    def wilson_ci(results: List[Result], confidence: float = 0.95) -> Tuple[float, float, float]:
        """Wilson置信区间"""
        n = len(results)
        if n == 0:
            return 0.0, 0.0, 0.0
        
        p = Metrics.accuracy(results)
        z = stats.norm.ppf(1 - (1 - confidence) / 2)
        denom = 1 + z**2 / n
        center = (p + z**2 / (2*n)) / denom
        half = z * np.sqrt((p*(1-p) + z**2/(4*n)) / n) / denom
        
        return p, max(0, center - half), min(1, center + half)
    
    @staticmethod
    def win_matrix(results_by_strategy: Dict[str, List[Result]]) -> Dict[str, Dict[str, float]]:
        """计算胜率矩阵"""
        strategies = list(results_by_strategy.keys())
        if not strategies:
            return {}
        
        matrix = {s: {o: 0.0 for o in strategies} for s in strategies}
        
        by_problem = {}
        for s, results in results_by_strategy.items():
            for r in results:
                if r.problem_id not in by_problem:
                    by_problem[r.problem_id] = {}
                by_problem[r.problem_id][s] = r.correct
        
        for pid, outcomes in by_problem.items():
            for s1 in strategies:
                if s1 not in outcomes:
                    continue
                for s2 in strategies:
                    if s2 not in outcomes or s1 == s2:
                        continue
                    if outcomes[s1] and not outcomes[s2]:
                        matrix[s1][s2] += 1
        
        for s1 in strategies:
            for s2 in strategies:
                if s1 != s2:
                    total = len([p for p in by_problem.values() if s1 in p and s2 in p])
                    if total > 0:
                        matrix[s1][s2] /= total
        
        return matrix
    
    @staticmethod
    def failure_analysis(results: List[Result]) -> Dict[str, int]:
        """失败分类分析"""
        categories = {
            "wrong_calculation": 0,
            "logic_error": 0,
            "misinterpretation": 0,
            "tool_error": 0,
            "incomplete_answer": 0,
            "timeout": 0,
            "other": 0
        }
        
        for r in results:
            if r.correct:
                continue
            
            trace_text = str(r.trace).lower()
            answer = r.answer.lower()
            
            if "error" in trace_text or "invalid" in trace_text:
                categories["tool_error"] += 1
            elif len(answer) < 3 or "no answer" in answer:
                categories["incomplete_answer"] += 1
            elif any(w in trace_text for w in ["calculate", "computation"]):
                categories["wrong_calculation"] += 1
            elif any(w in trace_text for w in ["misunderstand", "confused"]):
                categories["misinterpretation"] += 1
            elif r.latency_ms > 60000:
                categories["timeout"] += 1
            else:
                categories["other"] += 1
        
        return categories
    
    @staticmethod
    def summary_stats(results: List[Result]) -> Dict:
        """汇总统计"""
        if not results:
            return {}
        return {
            "total": len(results),
            "correct": sum(1 for r in results if r.correct),
            "avg_latency": sum(r.latency_ms for r in results) / len(results),
            "total_latency": sum(r.latency_ms for r in results)
        }