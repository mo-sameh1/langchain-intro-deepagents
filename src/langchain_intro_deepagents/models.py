"""Model factories shared by course modules."""

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from pydantic import SecretStr

from langchain_intro_deepagents.settings import Settings, get_settings


def get_chat_model(settings: Settings | None = None) -> BaseChatModel:
    """Build the configured chat model without invoking it."""

    resolved = settings or get_settings()
    if resolved.model_provider == "ollama":
        return ChatOllama(
            model=resolved.ollama_model,
            base_url=resolved.ollama_base_url,
            num_ctx=resolved.ollama_num_ctx,
            num_gpu=resolved.ollama_num_gpu,
            temperature=resolved.ollama_temperature,
            keep_alive=resolved.ollama_keep_alive,
            validate_model_on_init=resolved.ollama_validate_model,
        )

    if not resolved.groq_api_key:
        msg = "GROQ_API_KEY is required when MODEL_PROVIDER=groq"
        raise ValueError(msg)

    return ChatGroq(
        api_key=SecretStr(resolved.groq_api_key),
        model=resolved.groq_model,
        temperature=resolved.groq_temperature,
        max_tokens=resolved.groq_max_tokens,
        timeout=resolved.groq_timeout,
        max_retries=resolved.groq_max_retries,
    )
