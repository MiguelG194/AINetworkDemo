import json
import os
import litellm
from smolagents import LiteLLMModel

litellm.drop_params = True


class SingleToolLiteLLMModel(LiteLLMModel):
    """Keeps strictly one tool call per step (helps smaller local models like 3B)."""

    def generate(self, *args, **kwargs):
        message = super().generate(*args, **kwargs)
        if getattr(message, "tool_calls", None) and len(message.tool_calls) > 1:
            message.tool_calls = message.tool_calls[:1]
        return message

    def parse_tool_calls(self, message):
        try:
            return super().parse_tool_calls(message)
        except Exception:
            if message.content:
                idx = message.content.find('{"name"')
                if idx == -1:
                    idx = message.content.find("{")
                if idx != -1:
                    _, end = json.JSONDecoder().raw_decode(message.content, idx)
                    message.content = message.content[idx:end]
                    return super().parse_tool_calls(message)
            raise


def create_model(
    model_id: str = "ollama_chat/qwen2.5-coder:3b",
    api_base: str | None = None,
    temperature: float = 0.0,
    num_ctx: int = 8192,
):
    if model_id.startswith("ollama"):
        return SingleToolLiteLLMModel(
            model_id=model_id,
            api_base=api_base or os.getenv("OLLAMA_API_BASE") or "http://localhost:11434",
            num_ctx=num_ctx,
            temperature=temperature,
        )

    if model_id.startswith("gemini/"):
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError("GEMINI_API_KEY environment variable is not set.")
        return SingleToolLiteLLMModel(
            model_id=model_id,
            temperature=temperature,
        )

    raise ValueError(
        f"Unsupported model '{model_id}'. "
        "Use an Ollama model ('ollama_chat/...') or Gemini model ('gemini/...')."
    )