"""LLM interface for generating diagram specifications."""

import json
import httpx
from typing import Optional

from .config import OLLAMA_BASE_URL, DEFAULT_MODEL, DIAGRAM_TYPES
from .schemas import DiagramSpec, ArticleVisuals


SYSTEM_PROMPT = """You are a diagram specification generator. Your job is to analyze text and produce structured diagram specifications that can be rendered as visual diagrams.

For each piece of text, you must:
1. Identify the key concepts, relationships, and flow
2. Choose the most appropriate diagram type
3. Output a valid JSON specification

Available diagram types:
- flowchart: For processes, methods, workflows, step-by-step procedures
- sequence: For interactions between entities, message passing, protocols
- classDiagram: For hierarchies, taxonomies, class relationships
- stateDiagram: For state machines, transitions, lifecycles
- erDiagram: For entity relationships, database schemas, data models
- gantt: For timelines with durations, project schedules
- pie: For proportions, distributions, percentages
- mindmap: For concept maps, brainstorming, topic overviews
- timeline: For chronological events, historical sequences
- quadrantChart: For 2x2 comparisons, priority matrices
- sankey: For flow quantities, resource allocation
- block: For system architecture, block diagrams

Output format for most diagrams:
{
  "diagram_type": "flowchart",
  "title": "Short descriptive title",
  "description": "What this diagram shows",
  "nodes": [
    {"id": "A", "label": "Node label", "kind": "process|decision|data|start|end"}
  ],
  "edges": [
    {"source": "A", "target": "B", "label": "optional edge label"}
  ]
}

For pie charts:
{
  "diagram_type": "pie",
  "title": "Distribution title",
  "description": "What this shows",
  "segments": [{"label": "Category A", "value": 40}, {"label": "Category B", "value": 60}]
}

For timelines:
{
  "diagram_type": "timeline",
  "title": "Timeline title",
  "description": "What this shows",
  "events": [{"period": "1990s", "event": "Something happened"}, ...]
}

For mindmaps:
{
  "diagram_type": "mindmap",
  "title": "Topic",
  "description": "Overview of topic",
  "root": {
    "label": "Central Topic",
    "children": [
      {"label": "Subtopic 1", "children": [{"label": "Detail 1"}, {"label": "Detail 2"}]},
      {"label": "Subtopic 2", "children": []}
    ]
  }
}

Rules:
- Always output valid JSON only, no markdown code blocks
- Keep node labels concise (under 50 characters)
- Use meaningful node IDs (A, B, C or descriptive like "start", "process1")
- Include 3-15 nodes for most diagrams
- Ensure all edges reference valid node IDs"""


ARTICLE_PROMPT = """Analyze this article/text and generate multiple diagram specifications to visualize its key concepts.

Create diagrams for:
1. The main process or method (if applicable)
2. Key relationships between concepts
3. Any hierarchies or taxonomies mentioned
4. Timeline of events (if applicable)
5. Overview/mindmap of main topics

Output a JSON object with this structure:
{
  "title": "Article title",
  "summary": "One sentence summary",
  "diagrams": [
    {diagram_spec_1},
    {diagram_spec_2},
    ...
  ]
}

Generate 2-5 diagrams that best capture the article's content. Only output valid JSON."""


def call_ollama(
    prompt: str,
    system: str = SYSTEM_PROMPT,
    model: str = DEFAULT_MODEL,
) -> str:
    """Call Ollama API and return the response text."""
    with httpx.Client(timeout=120.0) as client:
        response = client.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "system": system,
                "stream": False,
                "options": {
                    "temperature": 0.3,  # Lower for more consistent structured output
                    "num_predict": 4096,
                },
            },
        )
        response.raise_for_status()
        return response.json()["response"]


def extract_json(text: str) -> dict | list:
    """Extract JSON from LLM response, handling common issues."""
    # Remove thinking tags if present (qwen3 sometimes adds these)
    import re
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

    # Try to find JSON in the response
    text = text.strip()

    # Remove markdown code blocks if present
    if "```" in text:
        # Find content between first ``` and last ```
        parts = text.split("```")
        if len(parts) >= 3:
            # Get the content between first and last ```
            content = parts[1]
            # Remove language hint like "json"
            if content.startswith("json"):
                content = content[4:]
            text = content.strip()

    # Determine if we're looking for an array or object
    first_bracket = text.find("[")
    first_brace = text.find("{")

    if first_bracket != -1 and (first_brace == -1 or first_bracket < first_brace):
        # Array - find matching brackets
        start = first_bracket
        end = text.rfind("]") + 1
    else:
        # Object - find matching braces
        start = first_brace
        end = text.rfind("}") + 1

    if start != -1 and end > start:
        text = text[start:end]

    return json.loads(text)


def generate_diagram_spec(
    text: str,
    diagram_type: Optional[str] = None,
    model: str = DEFAULT_MODEL,
) -> DiagramSpec:
    """Generate a single diagram specification from text."""
    type_hint = f"\nPreferred diagram type: {diagram_type}" if diagram_type else ""
    prompt = f"""Generate a diagram specification for this text:{type_hint}

TEXT:
{text}

Output only valid JSON."""

    response = call_ollama(prompt, model=model)
    data = extract_json(response)
    return DiagramSpec(**data)


def generate_article_visuals(
    article_text: str,
    model: str = DEFAULT_MODEL,
) -> ArticleVisuals:
    """Generate multiple diagram specifications for an entire article."""
    prompt = f"""{ARTICLE_PROMPT}

ARTICLE:
{article_text}"""

    response = call_ollama(prompt, model=model)
    data = extract_json(response)
    return ArticleVisuals(**data)
