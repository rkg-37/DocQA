from langchain_core.messages import BaseMessage, AIMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from langchain_core.language_models import BaseChatModel
import httpx
from typing import Any

class CustomRAGChatModel(BaseChatModel):
    base_url: str
    api_key: str
    model: str
    max_tokens: int = 100
    client: Any = None

    def model_post_init(self, __context) -> None:
        self.client = httpx.Client(
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "accept": "application/json"
            },
            timeout=httpx.Timeout(60.0)
        )

    @property
    def _llm_type(self) -> str:
        return "custom-rag-chat"

    def _generate(self, messages: list[BaseMessage], stop=None, **kwargs) -> ChatResult:
        formatted = [
            {"role": "user" if m.type == "human" else m.type, "content": m.content}
            for m in messages
        ]
        payload = {
            "model": self.model,
            "messages": formatted,
            "max_tokens": self.max_tokens,
            "stream": False
        }
        if stop:
            payload["stop"] = stop

        response = self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload
        )
        response.raise_for_status()
        data = response.json()

        content = data["choices"][0]["message"]["content"]
        return ChatResult(
            generations=[ChatGeneration(message=AIMessage(content=content))]
        )