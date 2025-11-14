"""Anthropic Claude provider implementation."""

from typing import List, Generator, Dict, Any
from anthropic import Anthropic
from .base import BaseLLMProvider, Message


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude API provider."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize Anthropic provider.

        Args:
            config: Provider configuration including api_key and model
        """
        super().__init__(config)
        api_key = config.get("api_key")

        if not api_key:
            raise ValueError("Anthropic API key is required")

        self.client = Anthropic(api_key=api_key)

    def chat(
        self,
        messages: List[Message],
        stream: bool = True
    ) -> Generator[str, None, None]:
        """Send chat messages to Anthropic and get response.

        Args:
            messages: List of chat messages
            stream: Whether to stream the response

        Yields:
            Response text chunks
        """
        # Anthropic requires system messages to be separate
        system_message = None
        formatted_messages = []

        for msg in messages:
            if msg.role == "system":
                system_message = msg.content
            else:
                formatted_messages.append(msg.to_dict())

        kwargs = {
            "model": self.model,
            "messages": formatted_messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens or 4096,
        }

        if system_message:
            kwargs["system"] = system_message

        if stream:
            with self.client.messages.stream(**kwargs) as response_stream:
                for text in response_stream.text_stream:
                    yield text
        else:
            response = self.client.messages.create(**kwargs)
            yield response.content[0].text

    def get_model_name(self) -> str:
        """Get the current model name.

        Returns:
            Model name
        """
        return self.model
