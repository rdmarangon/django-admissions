# core/sessions/session_namespace.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Optional, Protocol

from rest_framework.exceptions import ValidationError


# =============================================================================
# Integrity Strategy (Pattern: Strategy)
# =============================================================================


class IntegrityStrategy(Protocol):
    """
    Protocol defining the interface for session data validation strategies.

    This allows plugging in different behaviors, such as digital signatures,
    checksum verification, or audit logging, whenever the session state changes.
    """

    def on_set(self, sess: Dict[str, Any], updated_keys: Iterable[str]) -> None:
        """Invoked immediately after values are updated in the namespace."""
        ...

    def validate(self, sess: Dict[str, Any], required_keys: Iterable[str]) -> None:
        """Invoked to validate the consistency of existing data."""
        ...


class NoopIntegrity:
    """
    A Null Object implementation of the IntegrityStrategy.

    Used when sessions are managed entirely server-side (e.g., database or cache
    backends) and do not require additional integrity checks per operation.
    """

    def on_set(self, sess: Dict[str, Any], updated_keys: Iterable[str]) -> None:
        return

    def validate(self, sess: Dict[str, Any], required_keys: Iterable[str]) -> None:
        return


# =============================================================================
# Session Namespace (Dictionary Encapsulation)
# =============================================================================


@dataclass(frozen=True)
class SessionNamespace:
    """
    Abstraction to manage an isolated scope (namespace) within the Django session.

    This prevents key collisions at the session root and provides utility methods
    for safe manipulation of nested dictionaries.

    Attributes:
        key (str): The primary key under which data is stored in the session.
        integrity (IntegrityStrategy): The validation strategy to be applied.
    """

    key: str
    integrity: IntegrityStrategy = NoopIntegrity()

    def reset(self, session) -> None:
        """Completely removes the namespace from the session."""
        session.pop(self.key, None)
        session.modified = True

    def get(self, session) -> Dict[str, Any]:
        """Retrieves the namespace dictionary or an empty dict if it does not exist."""
        d = session.get(self.key)
        return d if isinstance(d, dict) else {}

    def set(self, session, **kwargs: Any) -> None:
        """
        Updates or inserts keys into the namespace dictionary.

        Flags the session as modified to ensure persistence by the Django
        session backend.
        """
        d = session.setdefault(self.key, {})
        if not isinstance(d, dict):
            session[self.key] = {}
            d = session[self.key]

        d.update(kwargs)

        self.integrity.on_set(d, kwargs.keys())
        session.modified = True

    def delete(self, session, *keys: str) -> None:
        """Removes specific keys from within the namespace."""
        d = session.get(self.key)
        if not isinstance(d, dict):
            return
        for k in keys:
            d.pop(k, None)
        session.modified = True

    def require(
        self, session, *keys: str, detail: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Ensures mandatory keys are present within the namespace.

        Args:
            session: The Django request session object.
            *keys: Keys that must be present in the namespace.
            detail: Custom error message for the ValidationError.

        Returns:
            Dict[str, Any]: The validated namespace dictionary.

        Raises:
            ValidationError: If any of the required keys are missing.
        """
        sessao = self.get(session)
        if any(k not in sessao for k in keys):
            raise ValidationError({"detail": detail})

        self.integrity.validate(sessao, keys)
        return sessao
