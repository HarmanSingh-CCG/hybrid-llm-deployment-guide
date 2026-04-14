"""
Hybrid LLM Kit — Local LLM inference layer with intelligent routing.

Provides a drop-in replacement for cloud LLM clients using Ollama,
with a hybrid router that intelligently routes between a local model
and a cloud API based on task complexity.

Modules:
    config              - All configuration in one place
    cloud_client        - Anthropic Claude API wrapper (cloud backend)
    ollama_client       - Ollama API wrapper (local backend)
    prompt_translator   - Adapts cloud prompts for local models
    capability_assessor - Scores task complexity for routing
    hybrid_router       - Routes requests to local model or cloud API
"""

__version__ = "0.1.0"
