"""Base class for LLM providers."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Generator, Optional
from dataclasses import dataclass


@dataclass
class Message:
    """Represents a chat message."""

    role: str  # "user", "assistant", "system"
    content: str

    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary format.

        Returns:
            Dictionary representation
        """
        return {"role": self.role, "content": self.content}


class BaseLLMProvider(ABC):
    """Base class for all LLM providers."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize provider with configuration.

        Args:
            config: Provider configuration
        """
        self.config = config
        self.model = config.get("model")
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens")

    @abstractmethod
    def chat(
        self,
        messages: List[Message],
        stream: bool = True
    ) -> Generator[str, None, None]:
        """Send chat messages and get response.

        Args:
            messages: List of chat messages
            stream: Whether to stream the response

        Yields:
            Response text chunks

        Raises:
            Exception: If API call fails
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """Get the current model name.

        Returns:
            Model name
        """
        pass

    def format_messages(self, messages: List[Message]) -> List[Dict[str, str]]:
        """Format messages for API call.

        Args:
            messages: List of Message objects

        Returns:
            List of message dictionaries
        """
        return [msg.to_dict() for msg in messages]
