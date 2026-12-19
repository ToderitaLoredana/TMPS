"""Access-control policy and Proxy for protected quiz execution."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable

from .models import QuizResult
from .session import QuizRunner


class AccessPolicy(ABC):
    """Abstraction that decides whether a role may run a quiz."""

    @abstractmethod
    def allows(self, role: str) -> bool:
        """Return whether ``role`` is authorized."""


class RoleAccessPolicy(AccessPolicy):
    """Authorize roles from an immutable allow-list."""

    def __init__(self, allowed_roles: Iterable[str]) -> None:
        self._allowed_roles = frozenset(allowed_roles)

    def allows(self, role: str) -> bool:
        return role in self._allowed_roles


class AuthorizedQuizProxy(QuizRunner):
    """Protection Proxy that checks access before delegating unchanged."""

    def __init__(
        self,
        subject: QuizRunner,
        policy: AccessPolicy,
        role: str,
    ) -> None:
        self._subject = subject
        self._policy = policy
        self._role = role

    def run(self) -> QuizResult:
        if not self._policy.allows(self._role):
            raise PermissionError(f"role {self._role!r} cannot run this quiz")
        return self._subject.run()
