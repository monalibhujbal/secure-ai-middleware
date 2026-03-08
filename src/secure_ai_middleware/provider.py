from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        raise NotImplementedError


class EchoLLMProvider(LLMProvider):
    """Safe placeholder provider for demos and tests."""

    def generate(self, prompt: str) -> str:
        return f"Model response: {prompt}"
