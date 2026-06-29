"""
prompts.py
==========
Template rendering for LLM prompts.

Uses simple ``str.replace()`` instead of ``str.format()`` because the prompt
templates contain ``{`` and ``}`` in their JSON examples -- ``str.format()``
would choke on those.

Usage::

    text = render("research", COMPANY="Blinkit")
"""

from openradix_agents.config import PROMPTS_DIR


def render(template_name: str, **kwargs: str) -> str:
    """Load a prompt template and fill ``{{KEY}}`` placeholders.

    Parameters
    ----------
    template_name : str
        Base name (no extension) of a file in ``prompts/``.
    **kwargs
        Placeholder values, e.g. ``COMPANY="Blinkit"``.
        The template uses ``{{COMPANY}}``-style markers.

    Returns
    -------
    str
        The rendered prompt, ready to send to an LLM.
    """
    path = PROMPTS_DIR / f"{template_name}.md"
    text = path.read_text(encoding="utf-8")
    for key, value in kwargs.items():
        text = text.replace(f"{{{{{key}}}}}", str(value))
    return text
