"""
providers.py
============
One interface, three brains.

Every factory function returns a LangChain chat model with the same
``.invoke()`` method. Swapping or adding a model is a one-line change.

Factories
---------
* ``openrouter_llm()``  -- ChatOpenAI with ``base_url`` pointed at OpenRouter.
* ``groq_llm()``        -- ChatGroq for fast inference.
* ``gemini_llm()``      -- ChatGoogleGenerativeAI.

Dispatcher
----------
* ``get_llm(provider_name)`` -- returns the right model by short name.

The ``openrouter-alt`` name re-uses the OpenRouter key with a different model id
-- proof that "one key, many models" needs no code change.
"""

from openradix_agents import config


def openrouter_llm(model_id: str | None = None):
    """Return a ChatOpenAI pointed at the OpenRouter API."""
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=model_id or config.OPENROUTER_MODEL,
        openai_api_key=config.OPENROUTER_API_KEY,
        openai_api_base="https://openrouter.ai/api/v1",
        temperature=0.2,
        max_tokens=16000,
    )


def openrouter_alt_llm(model_id: str | None = None):
    """Return a second OpenRouter model -- same key, different brain."""
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=model_id or config.OPENROUTER_ALT_MODEL,
        openai_api_key=config.OPENROUTER_API_KEY,
        openai_api_base="https://openrouter.ai/api/v1",
        temperature=0.2,
        max_tokens=16000,
    )


def groq_llm(model_id: str | None = None):
    """Return a ChatGroq model for fast inference."""
    from langchain_groq import ChatGroq

    return ChatGroq(
        model=model_id or config.GROQ_MODEL,
        groq_api_key=config.GROQ_API_KEY,
        temperature=0.2,
        max_tokens=16000,
    )


def gemini_llm(model_id: str | None = None):
    """Return a ChatGoogleGenerativeAI model."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=model_id or config.GEMINI_MODEL,
        google_api_key=config.GOOGLE_API_KEY,
        temperature=0.2,
        max_output_tokens=16000,
    )


# --------------------------------------------------------------------------- #
# Dispatcher -- map short name -> factory
# --------------------------------------------------------------------------- #
_FACTORIES = {
    "openrouter": openrouter_llm,
    "openrouter-alt": openrouter_alt_llm,
    "groq": groq_llm,
    "gemini": gemini_llm,
}


def get_llm(provider_name: str):
    """Return a chat model by short provider name.

    Raises ``KeyError`` if the name is unknown.
    """
    factory = _FACTORIES.get(provider_name)
    if factory is None:
        raise KeyError(
            f"Unknown provider {provider_name!r}. "
            f"Choose from: {', '.join(_FACTORIES)}"
        )
    return factory()
