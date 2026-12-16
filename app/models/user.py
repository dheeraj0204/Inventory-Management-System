"""Data model representing an application user."""

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional
import sqlite3
from app.models.roles import get_role_definition


@dataclass
class User:
    """Represents an authenticated system user with 10-role RBAC metadata."""
    username: str
    full_name: str
    role: str = "Manager"
    email: Optional[str] = None
    created_at: Optional[str] = None
    last_login: Optional[str] = None
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        """Converts user instance to dictionary enriched with role portal and permissions."""
        d = asdict(self)
        rdef = get_role_definition(self.role)
        d["display_role"] = rdef.display_name
        d["portal_type"] = rdef.portal_type
        d["department"] = rdef.department
        d["badge_color"] = rdef.badge_color
        d["default_section"] = rdef.default_section
        d["permissions"] = list(rdef.permissions)
        return d

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "User":
        """Instantiates User from SQLite row object."""
        return cls(
            id=row["id"] if "id" in row.keys() else None,
            username=row["username"],
            full_name=row["full_name"],
            role=row["role"],
            email=row["email"] if "email" in row.keys() else None,
            created_at=row["created_at"] if "created_at" in row.keys() else None,
            last_login=row["last_login"] if "last_login" in row.keys() else None,
        )
