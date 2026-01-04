# Chitra-Katha

> *Chitra-Katha* (चित्र-कथा) means "visual story" in Sanskrit/Hindi

**Convert text to diagrams using local LLMs.** A local alternative to napkin.ai that runs entirely on your machine using Ollama.

## Features

- **100% Local** - No cloud APIs, runs on your machine with Ollama
- **12 Diagram Types** - Flowcharts, mind maps, timelines, and more
- **Multiple Output Formats** - Mermaid code, HTML preview, or JSON spec
- **Article Mode** - Generate multiple diagrams from a single article
- **Web UI** - Simple browser interface for interactive use

## Quick Start

### Prerequisites

1. **Ollama** - Install from [ollama.ai](https://ollama.ai)
2. **Python 3.10+**
3. **A local LLM model** (we recommend `qwen3:latest`)

```bash
# Install Ollama and pull a model
ollama pull qwen3:latest
```

### Installation

```bash
git clone https://github.com/thebeakers/chitra-katha.git
cd chitra-katha
pip install -r requirements.txt
```

### Usage

#### CLI - Single Diagram

```bash
# Basic usage - outputs Mermaid code
python cli.py diagram "The water cycle: evaporation from oceans, condensation in clouds, precipitation as rain"

# Output as HTML with live preview
python cli.py diagram "Photosynthesis process" --html -o diagram.html

# Specify diagram type
python cli.py diagram -t flowchart "Step 1: Gather data, Step 2: Analyze, Step 3: Report"

# Read from file
python cli.py diagram -f my_notes.txt --html -o output.html
```

#### CLI - Article Mode

Generate multiple diagrams from a longer text:

```bash
# Generate diagrams for an entire article
python cli.py article -f research_paper.txt

# Output as JSON (for programmatic use)
python cli.py article -f article.txt --json -o visuals.json

# Output as HTML
python cli.py article -f article.txt --html -o article_visuals.html
```

#### Web UI

```bash
python api.py
# Open http://localhost:8000
```

## Supported Diagram Types

| Type | Best For |
|------|----------|
| `flowchart` | Processes, methods, workflows |
| `sequence` | Interactions, protocols, message passing |
| `classDiagram` | Hierarchies, taxonomies, relationships |
| `stateDiagram` | State machines, transitions, lifecycles |
| `erDiagram` | Entity relationships, data models |
| `gantt` | Timelines with durations, schedules |
| `pie` | Proportions, distributions, percentages |
| `mindmap` | Concept maps, brainstorming, overviews |
| `timeline` | Chronological events, historical sequences |
| `quadrantChart` | 2x2 comparisons, priority matrices |
| `sankey` | Flow quantities, resource allocation |
| `block` | System architecture, block diagrams |

## Examples

### Example 1: Simple Flowchart

```bash
python cli.py diagram "Making coffee: grind beans, boil water, pour over grounds, wait 4 minutes, enjoy"
```

Output:
```mermaid
flowchart TD
    A[Grind Beans] --> B[Boil Water]
    B --> C[Pour Over Grounds]
    C --> D[Wait 4 Minutes]
    D --> E[Enjoy]
```

### Example 2: Mind Map

```bash
python cli.py diagram -t mindmap "Machine Learning: Supervised (Classification, Regression), Unsupervised (Clustering, Dimensionality Reduction), Reinforcement (Q-Learning, Policy Gradient)"
```

### Example 3: Timeline

```bash
python cli.py diagram -t timeline "History of AI: 1950s Turing Test, 1960s ELIZA, 1980s Expert Systems, 1997 Deep Blue, 2012 AlexNet, 2022 ChatGPT"
```

## Configuration

Edit `src/config.py` to customize:

```python
# Ollama server URL
OLLAMA_BASE_URL = "http://localhost:11434"

# Default model (change based on your hardware)
DEFAULT_MODEL = "qwen3:latest"  # or "llama3:8b", "mistral:7b", etc.
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web UI |
| `/api/diagram-types` | GET | List available diagram types |
| `/api/diagram` | POST | Generate single diagram |
| `/api/article` | POST | Generate diagrams for article |

### API Example

```bash
curl -X POST http://localhost:8000/api/diagram \
  -H "Content-Type: application/json" \
  -d '{"text": "The software development lifecycle", "output_format": "mermaid"}'
```

## Project Structure

```
chitra-katha/
├── cli.py              # Command-line interface
├── api.py              # FastAPI web server
├── requirements.txt    # Python dependencies
├── src/
│   ├── config.py       # Settings, diagram types
│   ├── schemas.py      # Pydantic models
│   ├── llm.py          # Ollama interface
│   └── renderer.py     # Mermaid generation
├── templates/
│   └── index.html      # Web UI
└── output/             # Generated files
```

## How It Works

```
Text Input
    ↓
Ollama LLM (analyzes text, identifies concepts & relationships)
    ↓
JSON Diagram Spec (structured representation)
    ↓
Mermaid Renderer (converts to Mermaid syntax)
    ↓
Output (Mermaid code / HTML / JSON)
```

## Tips

1. **Be descriptive** - More detail in your text = better diagrams
2. **Use structure words** - "first", "then", "leads to", "causes"
3. **Specify relationships** - "A depends on B", "X contains Y"
4. **Try different models** - Larger models often produce better results

## License

MIT License - See [LICENSE](LICENSE) for details.

## Credits

Built by [The Beakers](https://thebeakers.com) - Making STEM research accessible.

Inspired by [napkin.ai](https://napkin.ai).
