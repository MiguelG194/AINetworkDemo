from smolagents import LiteLLMModel


def create_model() -> LiteLLMModel:
    return LiteLLMModel(
        model_id="ollama_chat/qwen2.5-coder:3b",
        api_base="http://localhost:11434",
        num_ctx=4096,
        temperature=0.1,
    )