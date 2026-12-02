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


class TaskRepository(Protocol):
    def save(self, task: Task) -> None: ...
    def get(self, task_id: str) -> Task: ...
    def all(self) -> list[Task]: ...
    def delete(self, task_id: str) -> None: ...


class InMemoryTaskRepository:
    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}

    def save(self, task: Task) -> None:
        self._tasks[task.id] = task

    def get(self, task_id: str) -> Task:
        return self._tasks[task_id]

    def all(self) -> list[Task]:
        return list(self._tasks.values())

    def delete(self, task_id: str) -> None:
        del self._tasks[task_id]


class JsonTaskRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def _load(self) -> dict[str, Task]:
        if not self.path.exists():
            return {}
        return {d["id"]: Task(**d) for d in json.loads(self.path.read_text())}

    def _dump(self, tasks: dict[str, Task]) -> None:
        self.path.write_text(json.dumps([asdict(t) for t in tasks.values()], indent=2))

    def save(self, task: Task) -> None:
        tasks = self._load()
        tasks[task.id] = task
        self._dump(tasks)

    def get(self, task_id: str) -> Task:
        return self._load()[task_id]

    def all(self) -> list[Task]:
        return list(self._load().values())

    def delete(self, task_id: str) -> None:
        tasks = self._load()
        del tasks[task_id]
        self._dump(tasks)


class TaskService:
    def __init__(self, repo: TaskRepository, new_id: Callable[[], str] = lambda: uuid4().hex) -> None:
        self.repo = repo
        self.new_id = new_id

    def create(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("title must not be blank")
        task = Task(self.new_id(), title)
        self.repo.save(task)
        return task

    def complete(self, task_id: str) -> Task:
        task = replace(self.repo.get(task_id), done=True)
        self.repo.save(task)
        return task

    def pending(self) -> list[Task]:
        return [t for t in self.repo.all() if not t.done]
