from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ModelInfo:
    repo_id: str
    sha: str
    size_bytes: int
    gated: bool

    @property
    def size_gib(self) -> float:
        return self.size_bytes / (1024**3)


@dataclass(frozen=True, kw_only=True)
class ModelBase:
    name: str
    org: str
    sha: str
    size_bytes: int


@dataclass(frozen=True)
class NewModel(ModelBase):
    pass


@dataclass(frozen=True)
class RegisteredModel(ModelBase):
    id: int
    created_at: datetime
    updated_at: datetime

    @property
    def size_gib(self) -> float:
        return self.size_bytes / (1024**3)

    def __str__(self) -> str:
        return (
            f"[{self.id}] {self.org}/{self.name} - {self.size_gib:.2f} GiB "
            f"(sha {self.sha[:7]}, updated {self.updated_at:%Y-%m-%d %H:%M})"
        )
