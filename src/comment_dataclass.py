from dataclasses import dataclass

@dataclass
class Comment:
    id: int
    name: str
    message: str