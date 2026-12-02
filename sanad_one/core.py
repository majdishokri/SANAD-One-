from dataclasses import dataclass
from collections import deque
from hashlib import sha256
from typing import Iterable

@dataclass(frozen=True)
class Evidence:
    source_id: str
    locator: str
    content: str
    @property
    def digest(self):
        return sha256(self.content.encode('utf-8')).hexdigest()

@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    evidence: Evidence
    documented: bool = True

@dataclass(frozen=True)
class Impact:
    node: str
    path: tuple[Edge, ...]

@dataclass(frozen=True)
class DecisionRecord:
    question_id: str
    impacts: tuple[Impact, ...]
    coverage: str
    warnings: tuple[str, ...]
    tool: str = 'reference-proof'
    version: str = '0.1.0'
    review_status: str = 'unreviewed'

def impact(question_id: str, root: str, edges: Iterable[Edge], allowed_nodes: set[str], allowed_sources: set[str], max_hops: int = 12, max_nodes: int = 1000) -> DecisionRecord:
    if root not in allowed_nodes:
        return DecisionRecord(question_id, (), 'partial', ('root unavailable',))
    if max_hops < 0 or max_nodes < 1:
        raise ValueError('invalid traversal budget')
    graph: dict[str, list[Edge]] = {}
    for edge in edges:
        if edge.documented:
            graph.setdefault(edge.source, []).append(edge)
    for outgoing in graph.values():
        outgoing.sort(key=lambda x: (x.target, x.evidence.source_id, x.evidence.locator, x.evidence.digest))
    seen = {root}
    queue = deque([(root, ())])
    result = []
    warnings = set()
    while queue:
        current, path = queue.popleft()
        for edge in graph.get(current, ()):
            if edge.target not in allowed_nodes or edge.evidence.source_id not in allowed_sources:
                warnings.add('unavailable evidence or node')
                continue
            if not edge.evidence.locator.strip() or not edge.evidence.content.strip():
                warnings.add('missing evidence')
                continue
            if edge.target in seen:
                continue
            if len(path) >= max_hops or len(seen) >= max_nodes:
                warnings.add('traversal budget reached')
                continue
            seen.add(edge.target)
            next_path = path + (edge,)
            result.append(Impact(edge.target, next_path))
            queue.append((edge.target, next_path))
    return DecisionRecord(question_id, tuple(result), 'partial' if warnings else 'complete_within_input', tuple(sorted(warnings)))
