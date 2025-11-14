"""Session management for conversation history."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from .providers.base import Message


class Session:
    """Manages a conversation session."""

    def __init__(self, session_id: str, session_dir: Path):
        """Initialize session.

        Args:
            session_id: Unique session identifier
            session_dir: Directory to store session files
        """
        self.session_id = session_id
        self.session_dir = session_dir
        self.session_file = session_dir / f"{session_id}.json"
        self.messages: List[Message] = []
        self.metadata = {
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }

    def add_message(self, role: str, content: str):
        """Add a message to the session.

        Args:
            role: Message role (user, assistant, system)
            content: Message content
        """
        self.messages.append(Message(role=role, content=content))
        self.metadata["updated_at"] = datetime.now().isoformat()

    def get_messages(self) -> List[Message]:
        """Get all messages in the session.

        Returns:
            List of messages
        """
        return self.messages

    def save(self):
        """Save session to disk."""
        self.session_dir.mkdir(parents=True, exist_ok=True)

        data = {
            "session_id": self.session_id,
            "metadata": self.metadata,
            "messages": [
                {"role": msg.role, "content": msg.content}
                for msg in self.messages
            ]
        }

        with open(self.session_file, 'w') as f:
            json.dump(data, f, indent=2)

    def load(self) -> bool:
        """Load session from disk.

        Returns:
            True if session was loaded, False if file doesn't exist
        """
        if not self.session_file.exists():
            return False

        with open(self.session_file, 'r') as f:
            data = json.load(f)

        self.metadata = data.get("metadata", {})
        self.messages = [
            Message(role=msg["role"], content=msg["content"])
            for msg in data.get("messages", [])
        ]

        return True

    def clear(self):
        """Clear all messages from the session."""
        self.messages = []
        self.metadata["updated_at"] = datetime.now().isoformat()


class SessionManager:
    """Manages multiple conversation sessions."""

    def __init__(self, session_dir: Path):
        """Initialize session manager.

        Args:
            session_dir: Directory to store session files
        """
        self.session_dir = session_dir
        self.session_dir.mkdir(parents=True, exist_ok=True)

    def create_session(self, session_id: Optional[str] = None) -> Session:
        """Create a new session.

        Args:
            session_id: Optional session ID. If None, generates one.

        Returns:
            New session
        """
        if session_id is None:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        session = Session(session_id, self.session_dir)
        return session

    def load_session(self, session_id: str) -> Optional[Session]:
        """Load an existing session.

        Args:
            session_id: Session ID to load

        Returns:
            Loaded session or None if not found
        """
        session = Session(session_id, self.session_dir)
        if session.load():
            return session
        return None

    def list_sessions(self) -> List[str]:
        """List all available sessions.

        Returns:
            List of session IDs
        """
        session_files = self.session_dir.glob("*.json")
        return sorted([f.stem for f in session_files], reverse=True)

    def delete_session(self, session_id: str) -> bool:
        """Delete a session.

        Args:
            session_id: Session ID to delete

        Returns:
            True if session was deleted, False if not found
        """
        session_file = self.session_dir / f"{session_id}.json"
        if session_file.exists():
            session_file.unlink()
            return True
        return False
