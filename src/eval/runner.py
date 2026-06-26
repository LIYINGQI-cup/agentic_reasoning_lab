import json
import time
from pathlib import Path
from typing import Dict, List
from ..config import Config
from ..schemas import Problem, Result
from ..strategies import STRATEGIES
from .metrics import Metrics
from .judge import LLMJudge

class EvalRunner:
    """评估运行器"""
    
    def __init__(self):
        self.results: Dict[str, List[Result]] = {}
        self.problems: List[Problem] = []
        self.metrics = Metrics()
        self.judge = LLMJudge()
    
    def load_problems(self, path: Path) -> List[Problem]:
        """加载问题，如果文件不存在则创建默认问题"""
        if not path.exists():
            print(f"⚠️ {path} not found, creating default problems...")
            self._create_default_problems(path)
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 只取前 NUM_PROBLEMS 个
        limit = min(Config.NUM_PROBLEMS, len(data))
        self.problems = [Problem(**p) for p in data[:limit]]
        return self.problems
    
    def _create_default_problems(self, path: Path):
        """创建默认的测试问题"""
        import json
        path.parent.mkdir(parents=True, exist_ok=True)
        
        default_problems = [
            {"id": "p001", "question": "What is 3 + 5 * 2?", "answer": "13", "category": "math"},
            {"id": "p002", "question": "If a train travels 60 miles in 2 hours, what is its speed in mph?", "answer": "30", "category": "math"},
            {"id": "p003", "question": "What is the square root of 144?", "answer": "12", "category": "math"},
            {"id": "p004", "question": "A shirt costs $25 and is on sale for 20% off. What is the sale price?", "answer": "20", "category": "math"},
            {"id": "p005", "question": "What is 7 * 8 + 3?", "answer": "59", "category": "math"},
            {"id": "p006", "question": "If x + 5 = 12, what is x?", "answer": "7", "category": "math"},
            {"id": "p007", "question": "What is the area of a rectangle with length 8 and width 3?", "answer": "24", "category": "math"},
            {"id": "p008", "question": "What is 15% of 200?", "answer": "30", "category": "math"},
            {"id": "p009", "question": "If a pizza has 8 slices and you eat 3, what fraction is left?", "answer": "5/8", "category": "math"},
            {"id": "p010", "question": "What is 10 + 20 * 3?", "answer": "70", "category": "math"},
            {"id": "p011", "question": "A car uses 5 liters per 100 km. How many liters for 250 km?", "answer": "12.5", "category": "math"},
            {"id": "p012", "question": "What is the perimeter of a square with side 6?", "answer": "24", "category": "math"},
            {"id": "p013", "question": "If you have $100 and spend $37, how much money do you have left?", "answer": "63", "category": "math"},
            {"id": "p014", "question": "What is 4^3?", "answer": "64", "category": "math"},
            {"id": "p015", "question": "A book has 200 pages. You read 40 pages per day. How many days to finish?", "answer": "5", "category": "math"},
            {"id": "p016", "question": "What is 2/3 + 1/4?", "answer": "0.9167", "category": "math"},
            {"id": "p017", "question": "If a rectangle has area 48 and width 6, what is the length?", "answer": "8", "category": "math"},
            {"id": "p018", "question": "What is 100 - 7 * 8?", "answer": "44", "category": "math"},
            {"id": "p019", "question": "A train travels at 80 km/h for 2.5 hours. How far does it travel?", "answer": "200", "category": "math"},
            {"id": "p020", "question": "What is the average of 5, 10, and 15?", "answer": "10", "category": "math"},
            {"id": "p021", "question": "If you buy 3 items at $12 each, what is the total cost?", "answer": "36", "category": "math"},
            {"id": "p022", "question": "What is 9 * 9 + 9?", "answer": "90", "category": "math"},
            {"id": "p023", "question": "A triangle has sides 3, 4, and 5. What is the perimeter?", "answer": "12", "category": "math"},
            {"id": "p024", "question": "What is the square of 11?", "answer": "121", "category": "math"},
            {"id": "p025", "question": "If you have 25 apples and give away 7, how many left?", "answer": "18", "category": "math"},
            {"id": "p026", "question": "What is 50 * 4 / 2?", "answer": "100", "category": "math"},
            {"id": "p027", "question": "A recipe calls for 2 eggs per person. How many eggs for 6 people?", "answer": "12", "category": "math"},
            {"id": "p028", "question": "What is 3^4?", "answer": "81", "category": "math"},
            {"id": "p029", "question": "If a book costs $45 and is discounted 10%, what is the new price?", "answer": "40.5", "category": "math"},
            {"id": "p030", "question": "What is the sum of angles in a triangle?", "answer": "180", "category": "math"}
        ]
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(default_problems, f, ensure_ascii=False, indent=2)
        print(f"✅ Created {len(default_problems)} default problems in {path}")
    
    def run_all(self) -> Dict[str, List[Result]]:
        """运行所有策略"""
        for name, strategy_cls in STRATEGIES.items():
            print(f"\n  🏃 Running {name}...")
            strategy = strategy_cls()
            self.results[name] = []
            
            for i, p in enumerate(self.problems, 1):
                print(f"    [{i}/{len(self.problems)}] {p.question[:40]}...", end=" ")
                start = time.time()
                r = strategy.solve(p)
                r.latency_ms = (time.time() - start) * 1000
                self.results[name].append(r)
                print(f"{'✅' if r.correct else '❌'} ({r.latency_ms:.0f}ms)")
        
        return self.results
    
    def report(self):
        """生成完整报告"""
        print("\n" + "="*70)
        print("📊 EVALUATION REPORT")
        print("="*70)
        
        # 1. 准确率 + CI
        print("\n📈 Accuracy with 95% Confidence Interval:")
        print("-"*50)
        for name, results in self.results.items():
            acc, lower, upper = self.metrics.wilson_ci(results)
            print(f"  {name:20} {acc:.2%}  [{lower:.2%}, {upper:.2%}]")
        
        # 2. Win Matrix
        print("\n🏆 Win Matrix (row beats column):")
        print("-"*50)
        matrix = self.metrics.win_matrix(self.results)
        strategies = list(matrix.keys())
        
        header = " " * 20
        for s in strategies:
            header += f"{s[:10]:>12}"
        print(header)
        print("-"*60)
        
        for s1 in strategies:
            row = f"{s1[:20]:20}"
            for s2 in strategies:
                if s1 == s2:
                    row += f"{'—':>12}"
                else:
                    row += f"{matrix[s1][s2]:>12.2%}"
            print(row)
        
        # 3. Failure Analysis
        print("\n📊 Failure Analysis:")
        print("-"*50)
        for name, results in self.results.items():
            failures = self.metrics.failure_analysis(results)
            total_fail = sum(failures.values())
            correct = sum(1 for r in results if r.correct)
            total = len(results)
            
            print(f"\n  {name}: {correct}/{total} correct ({correct/total:.1%})")
            if total_fail > 0:
                print(f"    Failures ({total_fail}):")
                for cat, count in failures.items():
                    if count > 0:
                        print(f"      {cat}: {count} ({count/total_fail:.1%})")
        
        # 4. Judge Sanity Check
        if self.results:
            first_strategy = list(self.results.keys())[0]
            sanity = self.judge.sanity_check(
                self.problems[:8],
                self.results[first_strategy][:8]
            )
            print(f"\n🤖 LLM-Judge Agreement: {sanity['agreement']:.1%} ({sanity['n']} samples)")
        
        # 5. Latency
        print("\n⏱️ Latency Summary:")
        print("-"*50)
        for name, results in self.results.items():
            stats = self.metrics.summary_stats(results)
            print(f"  {name:20} Avg: {stats['avg_latency']:.0f}ms | Total: {stats['total_latency']/1000:.1f}s")
    
    def save_baseline(self, path: Path):
        """保存基线结果"""
        data = {}
        for name, results in self.results.items():
            data[name] = [
                {
                    "problem_id": r.problem_id,
                    "answer": r.answer,
                    "correct": r.correct,
                    "latency_ms": r.latency_ms
                }
                for r in results
            ]
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n💾 Baseline saved to {path}")