from dataclasses import dataclass, field, asdict

@dataclass
class Student:
    student_id: str
    name: str
    program: str
    semester: int = 1
    completed: list = field(default_factory=list)
    failed: list = field(default_factory=list)
    gpa: float | None = None
    preferences: str = ""

    def to_dict(self):
        return asdict(self)
