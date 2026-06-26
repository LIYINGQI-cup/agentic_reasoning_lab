#!/usr/bin/env python
"""
Agentic Reasoning Lab - 多策略推理评估系统
"""

import sys
from pathlib import Path
from src.config import Config
from src.eval import EvalRunner
from src.observability import Tracer, Replayer
from src.strategies import STRATEGIES

def main():
    print("🧪 Agentic Reasoning Lab")
    print("="*70)
    
    # 1. 加载问题
    runner = EvalRunner()
    problems_path = Path(__file__).parent / "data" / "problems.json"
    problems = runner.load_problems(problems_path)
    print(f"\n📚 Loaded {len(problems)} problems")
    
    # 2. 运行评估
    print("\n🚀 Running all strategies...")
    results = runner.run_all()
    
    # 3. 保存基线
    baseline_path = Config.BASE_DIR / "baseline.json"
    runner.save_baseline(baseline_path)
    
    # 4. 打印报告
    runner.report()
    
    # 5. 显示同一问题的不同策略对比
    print("\n" + "="*70)
    print("📋 Same Problem, Different Strategies")
    print("="*70)
    
    example = problems[0]
    print(f"\nProblem: {example.question}")
    print(f"Answer: {example.answer}\n")
    
    for name, res in runner.results.items():
        r = res[0]
        emoji = "✅" if r.correct else "❌"
        print(f"  {name:20} → {r.answer[:60]}")
        print(f"                   {emoji} Correct: {r.correct}, Latency: {r.latency_ms:.0f}ms")
    
    # 6. 显示ToT树（如果有）
    if "tree_of_thoughts" in runner.results:
        print("\n" + "="*70)
        print("🌳 Tree-of-Thoughts Trace Example")
        print("="*70)
        tot_result = runner.results["tree_of_thoughts"][0]
        branch_count = 0
        for step in tot_result.trace:
            if "Branch" in step.get("step", ""):
                branch_count += 1
                if branch_count <= 5:
                    print(f"  {step['step']}: {step['output'][:60]}...")
            if "TreeSummary" in step.get("step", ""):
                print(f"\n  {step['step']}: {step['output']}")
    
    # 7. 演示回放
    print("\n" + "="*70)
    print("🔄 Replay Demo")
    print("="*70)
    
    tracer = Tracer()
    replayer = Replayer()
    
    # 保存一个trace
    if runner.results:
        first_strategy = list(runner.results.keys())[0]
        first_result = runner.results[first_strategy][0]
        trace_path = tracer.save(first_result)
        trace_id = Path(trace_path).stem
        print(f"\n  Saved trace: {trace_id}")
        
        # 回放
        replay_result = replayer.replay(trace_id)
        if "error" not in replay_result:
            print(f"  Replay successful!")
            print(f"    Original correct: {replay_result['original']['correct']}")
            print(f"    Replay correct: {replay_result['replay']['correct']}")
    
    print("\n" + "="*70)
    print("✅ All tests completed!")
    print("="*70)

if __name__ == "__main__":
    main()