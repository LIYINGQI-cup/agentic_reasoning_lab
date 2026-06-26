import math
import re
from typing import Optional

class Calculator:
    """共享的计算器工具 - 所有策略共用"""
    
    def __init__(self):
        self.allowed_functions = {
            'sqrt': math.sqrt,
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'log': math.log,
            'exp': math.exp,
            'pi': math.pi,
            'e': math.e,
        }
    
    def evaluate(self, expression: str) -> Optional[float]:
        """安全计算数学表达式"""
        try:
            expr = expression.strip()
            # 只允许安全字符
            allowed = set('0123456789+-*/()., ')
            safe = ''.join(c for c in expr if c in allowed or c.isalpha())
            
            for name, func in self.allowed_functions.items():
                if name in safe:
                    safe = safe.replace(name, str(func(1)))
            
            result = eval(safe, {"__builtins__": {}}, {})
            return float(result)
        except Exception:
            return None
    
    def __call__(self, expr: str) -> str:
        result = self.evaluate(expr)
        if result is None:
            return f"Error: Invalid expression"
        return f"= {result:.4f}"