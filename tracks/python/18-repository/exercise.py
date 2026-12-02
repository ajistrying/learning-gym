import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Protocol
from uuid import uuid4


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    done: bool = False


# TODO: TaskRepository, InMemoryTaskRepository, JsonTaskRepository, TaskService (see lesson.md)
