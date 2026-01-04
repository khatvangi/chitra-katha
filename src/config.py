"""Configuration for napkin-local."""

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "qwen3:latest"  # Use qwen3:32b for higher quality (slower)

# All supported Mermaid diagram types
DIAGRAM_TYPES = [
    "flowchart",      # Processes, methods, workflows
    "sequence",       # Interactions between entities
    "classDiagram",   # Relationships, hierarchies
    "stateDiagram",   # State transitions
    "erDiagram",      # Entity relationships
    "gantt",          # Timelines, schedules
    "pie",            # Proportions, distributions
    "mindmap",        # Concept maps, brainstorming
    "timeline",       # Historical/chronological events
    "quadrantChart",  # 2x2 matrices, comparisons
    "sankey",         # Flow quantities
    "block",          # Block diagrams, architecture
]

# Map semantic categories to best diagram types
CATEGORY_TO_DIAGRAM = {
    "process": "flowchart",
    "method": "flowchart",
    "workflow": "flowchart",
    "steps": "flowchart",
    "interaction": "sequence",
    "communication": "sequence",
    "hierarchy": "classDiagram",
    "taxonomy": "classDiagram",
    "relationship": "erDiagram",
    "structure": "erDiagram",
    "state": "stateDiagram",
    "transition": "stateDiagram",
    "timeline": "timeline",
    "history": "timeline",
    "chronology": "timeline",
    "schedule": "gantt",
    "distribution": "pie",
    "proportion": "pie",
    "concept": "mindmap",
    "overview": "mindmap",
    "comparison": "quadrantChart",
    "matrix": "quadrantChart",
    "flow": "sankey",
    "quantity": "sankey",
    "architecture": "block",
    "system": "block",
}
