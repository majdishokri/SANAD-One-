"""Inactive research adapters cannot be silently selected."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Engine:
    name: str
    status: str
    repository: str

ENGINES = (
    Engine('proof', 'reference_only', 'ChangeProof'),
    Engine('mind', 'not_integrated', 'Qmine / BGE / UAE candidate'),
    Engine('math', 'not_integrated', 'HOK'),
    Engine('optimize', 'not_integrated', 'MFR'),
    Engine('sense', 'not_integrated', 'RC3 / SANAD-21'),
    Engine('predict', 'not_integrated', 'ANT'),
    Engine('edge', 'not_integrated', 'ANT Field'),
    Engine('trust', 'not_integrated', 'SANAD v27.5'),
)
