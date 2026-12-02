"""Bounded, read-only agent. The model selects an allowlisted tool; code owns results."""
from dataclasses import dataclass
import json
from typing import Protocol, Callable

@dataclass(frozen=True)
class Generation:
    text: str
    tokens: int

class Planner(Protocol):
    name: str
    def generate(self, prompt: str, max_new_tokens: int) -> Generation: ...

@dataclass(frozen=True)
class Tool:
    description: str
    run: Callable[[], dict]

class Agent:
    def __init__(self, planner: Planner, tools: dict[str, Tool], token_budget: int = 512):
        if type(token_budget) is not int or not 1 <= token_budget <= 12000:
            raise ValueError('invalid token budget')
        if not tools:
            raise ValueError('no tools')
        self.planner, self.tools, self.token_budget = planner, dict(tools), token_budget

    def ask(self, question: str) -> dict:
        report = {'model': self.planner.name, 'model_calls': 0, 'generated_tokens': 0,
                  'status': 'abstained', 'review_status': 'unreviewed', 'result': None}
        if not isinstance(question, str) or not question.strip() or len(question) > 4000:
            return {**report, 'reason': 'invalid question'}
        prompt = ('Select exactly one tool to answer the question, or abstain. '
                  'Return only a JSON object with one key "tool". '
                  'Never invent inputs or select unavailable tools. '
                  'Tools operate on pre-authorized scenario data.\n' +
                  json.dumps({'tools': {k:v.description for k,v in self.tools.items()},
                              'question': question}, ensure_ascii=False))
        report['model_calls'] = 1
        try:
            g = self.planner.generate(prompt, self.token_budget)
        except Exception:
            return {**report, 'reason': 'model failure'}
        if type(g.tokens) is not int or not 0 <= g.tokens <= self.token_budget:
            return {**report, 'reason': 'invalid generation accounting'}
        report['generated_tokens'] = g.tokens
        try:
            def strict_object(pairs):
                if len({k for k,_ in pairs}) != len(pairs):
                    raise ValueError('duplicate key')
                return dict(pairs)
            plan = json.loads(g.text, object_pairs_hook=strict_object)
            if not isinstance(plan, dict) or set(plan) != {'tool'} or not isinstance(plan['tool'], str):
                raise ValueError('invalid plan')
        except (ValueError, TypeError):
            return {**report, 'reason': 'invalid plan'}
        name = plan['tool']
        if name not in self.tools:
            return {**report, 'reason': 'no authorized tool'}
        try:
            result = self.tools[name].run()
        except Exception:
            return {**report, 'reason': 'tool failure', 'tool': name}
        if not isinstance(result, dict) or result.get('status') != 'ok':
            return {**report, 'reason': 'tool could not establish result', 'tool': name}
        return {**report, 'status': 'computed', 'tool': name, 'result': result}
