from abc import ABC, abstractmethod
from typing import Any


class IRepository(ABC):
    @abstractmethod
    def get_by_id(self, comment_id: int) -> dict[str, Any] | None:
        pass
    @abstractmethod
    def get_by_name(self, username: str) -> dict[str, Any] | None:
        pass
    @abstractmethod
    def add(self, comment_id: int, username: str, message: str) -> bool:
        pass
    @abstractmethod
    def update(self, comment_id: int, new_message: str) -> bool:
        pass
    @abstractmethod
    def delete(self, comment_id: int) -> bool:
        pass