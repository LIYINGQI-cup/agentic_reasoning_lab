class Prompts:
    # ReAct
    REACT_SYSTEM = "You are a reasoning agent. Use Thought-Action-Observation loop."
    REACT_PROMPT = """Problem: {problem}
{history}
Thought:"""
    
    # Plan-Execute
    PLAN_SYSTEM = "You are a planner. Create a step-by-step plan."
    PLAN_PROMPT = """Problem: {problem}
Plan:"""
    EXECUTE_SYSTEM = "You are an executor. Execute the given step."
    EXECUTE_PROMPT = """Plan: {plan}
Step: {step}
Result:"""
    
    # Self-Consistency
    SC_SYSTEM = "You are a solver. Solve the problem step by step."
    SC_PROMPT = """Problem: {problem}
Solution:"""
    
    # Tree-of-Thoughts
    TOT_SYSTEM = "You are exploring multiple reasoning paths."
    TOT_PROMPT = """Problem: {problem}
Current path: {path}
Generate {num} alternative next steps:"""
    TOT_EVAL = """Problem: {problem}
Solution: {solution}
Rate this solution on scale 1-10 (10=perfect):"""