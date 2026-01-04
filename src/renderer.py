"""Convert diagram specifications to Mermaid syntax and render."""

from typing import Optional
from .schemas import DiagramSpec


def spec_to_mermaid(spec: DiagramSpec) -> str:
    """Convert a DiagramSpec to Mermaid syntax."""
    if spec.raw_mermaid:
        return spec.raw_mermaid

    diagram_type = spec.diagram_type.lower()

    if diagram_type == "flowchart":
        return _flowchart(spec)
    elif diagram_type == "sequence":
        return _sequence(spec)
    elif diagram_type == "classdiagram":
        return _class_diagram(spec)
    elif diagram_type == "statediagram":
        return _state_diagram(spec)
    elif diagram_type == "erdiagram":
        return _er_diagram(spec)
    elif diagram_type == "gantt":
        return _gantt(spec)
    elif diagram_type == "pie":
        return _pie(spec)
    elif diagram_type == "mindmap":
        return _mindmap(spec)
    elif diagram_type == "timeline":
        return _timeline(spec)
    elif diagram_type == "quadrantchart":
        return _quadrant(spec)
    elif diagram_type == "sankey":
        return _sankey(spec)
    elif diagram_type == "block":
        return _block(spec)
    else:
        # Default to flowchart
        return _flowchart(spec)


def _escape_label(label: str) -> str:
    """Escape special characters in labels."""
    return label.replace('"', "'").replace("\n", " ")


def _flowchart(spec: DiagramSpec) -> str:
    """Generate flowchart Mermaid syntax."""
    lines = ["flowchart TD"]

    # Define nodes with shapes based on kind
    for node in spec.nodes:
        label = _escape_label(node.label)
        kind = (node.kind or "").lower()

        if kind in ("start", "end"):
            lines.append(f'    {node.id}(("{label}"))')  # Circle
        elif kind == "decision":
            lines.append(f'    {node.id}{{"{label}"}}')  # Diamond
        elif kind == "data":
            lines.append(f'    {node.id}[/"{label}"/]')  # Parallelogram
        else:
            lines.append(f'    {node.id}["{label}"]')  # Rectangle

    # Define edges
    for edge in spec.edges:
        if edge.label:
            lines.append(f'    {edge.source} -->|"{_escape_label(edge.label)}"| {edge.target}')
        else:
            lines.append(f'    {edge.source} --> {edge.target}')

    return "\n".join(lines)


def _sequence(spec: DiagramSpec) -> str:
    """Generate sequence diagram Mermaid syntax."""
    lines = ["sequenceDiagram"]

    # Declare participants
    for node in spec.nodes:
        lines.append(f'    participant {node.id} as {_escape_label(node.label)}')

    # Add interactions
    for edge in spec.edges:
        label = _escape_label(edge.label) if edge.label else "message"
        lines.append(f'    {edge.source}->>+{edge.target}: {label}')

    return "\n".join(lines)


def _class_diagram(spec: DiagramSpec) -> str:
    """Generate class diagram Mermaid syntax."""
    lines = ["classDiagram"]

    # Define classes
    for node in spec.nodes:
        lines.append(f'    class {node.id} {{')
        lines.append(f'        {_escape_label(node.label)}')
        lines.append('    }')

    # Define relationships
    for edge in spec.edges:
        rel_type = "-->"  # Default inheritance
        if edge.label:
            label = _escape_label(edge.label).lower()
            if "has" in label or "contains" in label:
                rel_type = "*--"
            elif "uses" in label:
                rel_type = "..>"
        lines.append(f'    {edge.source} {rel_type} {edge.target}')

    return "\n".join(lines)


def _state_diagram(spec: DiagramSpec) -> str:
    """Generate state diagram Mermaid syntax."""
    lines = ["stateDiagram-v2"]

    # Define states
    for node in spec.nodes:
        kind = (node.kind or "").lower()
        if kind == "start":
            lines.append(f'    [*] --> {node.id}')
        elif kind == "end":
            lines.append(f'    {node.id} --> [*]')
        lines.append(f'    {node.id}: {_escape_label(node.label)}')

    # Define transitions
    for edge in spec.edges:
        if edge.label:
            lines.append(f'    {edge.source} --> {edge.target}: {_escape_label(edge.label)}')
        else:
            lines.append(f'    {edge.source} --> {edge.target}')

    return "\n".join(lines)


def _er_diagram(spec: DiagramSpec) -> str:
    """Generate ER diagram Mermaid syntax."""
    lines = ["erDiagram"]

    # Define entities and relationships
    for edge in spec.edges:
        label = _escape_label(edge.label) if edge.label else "relates-to"
        # Use generic relationship notation
        lines.append(f'    {edge.source} ||--o{{ {edge.target} : "{label}"')

    return "\n".join(lines)


def _gantt(spec: DiagramSpec) -> str:
    """Generate Gantt chart Mermaid syntax."""
    lines = [
        "gantt",
        f"    title {_escape_label(spec.title)}",
        "    dateFormat YYYY-MM-DD",
    ]

    # Add tasks from nodes
    for i, node in enumerate(spec.nodes):
        lines.append(f'    {_escape_label(node.label)}: task{i}, 2024-01-{(i+1):02d}, 7d')

    return "\n".join(lines)


def _pie(spec: DiagramSpec) -> str:
    """Generate pie chart Mermaid syntax."""
    lines = [
        "pie showData",
        f'    title {_escape_label(spec.title)}',
    ]

    if spec.segments:
        for seg in spec.segments:
            lines.append(f'    "{_escape_label(seg["label"])}" : {seg["value"]}')

    return "\n".join(lines)


def _mindmap(spec: DiagramSpec) -> str:
    """Generate mindmap Mermaid syntax."""
    lines = ["mindmap"]

    def add_node(node: dict, indent: int = 1):
        prefix = "  " * indent
        label = _escape_label(node.get("label", ""))
        lines.append(f"{prefix}{label}")
        for child in node.get("children", []):
            add_node(child, indent + 1)

    if spec.root:
        add_node(spec.root)
    elif spec.nodes:
        # Fallback: use nodes as flat list
        lines.append(f"  {_escape_label(spec.title)}")
        for node in spec.nodes:
            lines.append(f"    {_escape_label(node.label)}")

    return "\n".join(lines)


def _timeline(spec: DiagramSpec) -> str:
    """Generate timeline Mermaid syntax."""
    lines = [
        "timeline",
        f"    title {_escape_label(spec.title)}",
    ]

    if spec.events:
        for event in spec.events:
            period = _escape_label(event.get("period", ""))
            desc = _escape_label(event.get("event", ""))
            lines.append(f"    {period} : {desc}")

    return "\n".join(lines)


def _quadrant(spec: DiagramSpec) -> str:
    """Generate quadrant chart Mermaid syntax."""
    lines = [
        "quadrantChart",
        f'    title {_escape_label(spec.title)}',
        '    x-axis Low --> High',
        '    y-axis Low --> High',
        '    quadrant-1 High Priority',
        '    quadrant-2 Quick Wins',
        '    quadrant-3 Low Priority',
        '    quadrant-4 Major Projects',
    ]

    # Place nodes as points
    for i, node in enumerate(spec.nodes):
        x = 0.3 + (i % 3) * 0.2
        y = 0.3 + (i // 3) * 0.2
        lines.append(f'    {_escape_label(node.label)}: [{x:.2f}, {y:.2f}]')

    return "\n".join(lines)


def _sankey(spec: DiagramSpec) -> str:
    """Generate Sankey diagram Mermaid syntax."""
    lines = ["sankey-beta"]

    for edge in spec.edges:
        value = 10  # Default flow value
        source_label = edge.source
        target_label = edge.target

        # Try to find actual labels from nodes
        for node in spec.nodes:
            if node.id == edge.source:
                source_label = _escape_label(node.label)
            if node.id == edge.target:
                target_label = _escape_label(node.label)

        lines.append(f'    {source_label},{target_label},{value}')

    return "\n".join(lines)


def _block(spec: DiagramSpec) -> str:
    """Generate block diagram Mermaid syntax."""
    lines = ["block-beta"]

    # Simple block layout
    lines.append("    columns 3")

    for node in spec.nodes:
        label = _escape_label(node.label)
        lines.append(f'    {node.id}["{label}"]')

    # Add connections
    for edge in spec.edges:
        lines.append(f'    {edge.source} --> {edge.target}')

    return "\n".join(lines)


def generate_html_preview(mermaid_code: str, title: str = "Diagram") -> str:
    """Generate a standalone HTML page with the Mermaid diagram."""
    return f'''<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <style>
        body {{
            font-family: system-ui, -apple-system, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        h1 {{
            color: #10b981;
            margin-bottom: 2rem;
        }}
        .mermaid {{
            background: #1e293b;
            padding: 2rem;
            border-radius: 8px;
            max-width: 100%;
            overflow-x: auto;
        }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="mermaid">
{mermaid_code}
    </div>
    <script>
        mermaid.initialize({{
            startOnLoad: true,
            theme: 'dark',
            themeVariables: {{
                primaryColor: '#10b981',
                primaryTextColor: '#fff',
                primaryBorderColor: '#10b981',
                lineColor: '#64748b',
                secondaryColor: '#3b82f6',
                tertiaryColor: '#1e293b'
            }}
        }});
    </script>
</body>
</html>'''
