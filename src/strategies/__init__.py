from .base import Strategy
from .react import ReActStrategy
from .plan_execute import PlanExecuteStrategy
from .self_consistency import SelfConsistencyStrategy
from .tree_of_thoughts import TreeOfThoughtsStrategy

# 运行所有4种策略（满足要求）
STRATEGIES = {
    "react": ReActStrategy,
    "plan_execute": PlanExecuteStrategy,
    "self_consistency": SelfConsistencyStrategy,
    "tree_of_thoughts": TreeOfThoughtsStrategy,
}

