import re
import requests
from typing import Optional
from .config import Config

def ollama_chat(model: str, system: str, user: str, temp: float = 0.3) -> str:
    """调用Ollama API"""
    try:
        resp = requests.post(
            f"{Config.OLLAMA_BASE_URL}/api/chat",
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                "stream": False,
                "options": {"temperature": temp, "num_predict": 512}
            },
            timeout=60
        )
        result = resp.json()
        return result.get("message", {}).get("content", "")
    except Exception as e:
        print(f"❌ Ollama error: {e}")
        return "Error: Unable to get response"

def extract_number(text: str) -> Optional[float]:
    """从文本中提取数字"""
    matches = re.findall(r'-?\d+\.?\d*', str(text))
    if matches:
        try:
            return float(matches[-1])
        except:
            return None
    return None

def check_answer(pred: str, actual: str) -> bool:
    """检查答案是否正确（数值容差或字符串匹配）"""
    if not pred or not actual:
        return False
    
    # 数值比较
    try:
        p = extract_number(pred)
        a = extract_number(actual)
        if p is not None and a is not None:
            return abs(p - a) < 0.01
    except:
        pass
    
    # 字符串比较
    return pred.strip().lower() == actual.strip().lower()