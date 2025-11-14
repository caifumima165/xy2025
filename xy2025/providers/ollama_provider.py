"""Ollama local model provider implementation."""

from typing import List, Generator, Dict, Any
import requests
from .base import BaseLLMProvider, Message


class OllamaProvider(BaseLLMProvider):
    """Ollama local LLM provider."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize Ollama provider.

        Args:
            config: Provider configuration including base_url and model
        """
        super().__init__(config)
        self.base_url = config.get("base_url", "http://localhost:11434")

    def chat(
        self,
        messages: List[Message],
        stream: bool = True
    ) -> Generator[str, None, None]:
        """Send chat messages to Ollama and get response.

        Args:
            messages: List of chat messages
            stream: Whether to stream the response

        Yields:
            Response text chunks
        """
        url = f"{self.base_url}/api/chat"
        formatted_messages = self.format_messages(messages)

        payload = {
            "model": self.model,
            "messages": formatted_messages,
            "stream": stream,
            "options": {
                "temperature": self.temperature,
            }
        }

        if self.max_tokens:
            payload["options"]["num_predict"] = self.max_tokens

        response = requests.post(url, json=payload, stream=stream)
        response.raise_for_status()

        if stream:
            for line in response.iter_lines():
                if line:
                    import json
                    data = json.loads(line)
                    if "message" in data and "content" in data["message"]:
                        yield data["message"]["content"]
        else:
            import json
            data = response.json()
            yield data["message"]["content"]

    def get_model_name(self) -> str:
        """Get the current model name.

        Returns:
            Model name
        """
        return self.model
