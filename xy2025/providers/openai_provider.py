"""OpenAI provider implementation."""

from typing import List, Generator, Dict, Any
from openai import OpenAI
from .base import BaseLLMProvider, Message


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API provider."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize OpenAI provider.

        Args:
            config: Provider configuration including api_key and model
        """
        super().__init__(config)
        api_key = config.get("api_key")
        base_url = config.get("base_url")

        if not api_key:
            raise ValueError("OpenAI API key is required")

        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url if base_url else None
        )

    def chat(
        self,
        messages: List[Message],
        stream: bool = True
    ) -> Generator[str, None, None]:
        """Send chat messages to OpenAI and get response.

        Args:
            messages: List of chat messages
            stream: Whether to stream the response

        Yields:
            Response text chunks
        """
        formatted_messages = self.format_messages(messages)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            stream=stream
        )

        if stream:
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        else:
            yield response.choices[0].message.content

    def get_model_name(self) -> str:
        """Get the current model name.

        Returns:
            Model name
        """
        return self.model
