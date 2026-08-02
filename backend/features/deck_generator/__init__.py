"""Deck generator feature — HTML slide deck generation."""

from backend.framework.feature import Feature
from backend.mcp_tools.deck_generator import create_deck_tools

deck_generator_feature = Feature(
    name="deck_generator",
    mcp_server_factory=lambda firm_id, **kwargs: create_deck_tools(deck_dir=kwargs.get("deck_dir")),
    mcp_server_name="deck-gen",
)
