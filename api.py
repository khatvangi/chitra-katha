#!/usr/bin/env python3
"""FastAPI web server for napkin-local."""

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Optional

from src.llm import generate_diagram_spec, generate_article_visuals
from src.renderer import spec_to_mermaid, generate_html_preview
from src.config import DIAGRAM_TYPES, DEFAULT_MODEL


app = FastAPI(
    title="napkin-local",
    description="Convert text to diagrams using local LLM",
    version="0.1.0"
)

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


class DiagramRequest(BaseModel):
    text: str
    diagram_type: Optional[str] = None
    model: str = DEFAULT_MODEL


class ArticleRequest(BaseModel):
    text: str
    model: str = DEFAULT_MODEL


class DiagramResponse(BaseModel):
    title: str
    description: str
    diagram_type: str
    mermaid: str
    html: str


class ArticleResponse(BaseModel):
    title: str
    summary: str
    diagrams: list[DiagramResponse]


@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the main web UI."""
    template_path = Path(__file__).parent / "templates" / "index.html"
    if template_path.exists():
        return template_path.read_text()
    return """
    <html>
    <head><title>napkin-local</title></head>
    <body>
        <h1>napkin-local</h1>
        <p>Web UI not found. Use the API endpoints:</p>
        <ul>
            <li>POST /api/diagram - Generate single diagram</li>
            <li>POST /api/article - Generate article visuals</li>
            <li>GET /api/diagram-types - List available diagram types</li>
        </ul>
    </body>
    </html>
    """


@app.get("/api/diagram-types")
async def get_diagram_types():
    """Get list of available diagram types."""
    return {"diagram_types": DIAGRAM_TYPES}


@app.post("/api/diagram", response_model=DiagramResponse)
async def create_diagram(request: DiagramRequest):
    """Generate a single diagram from text."""
    try:
        spec = generate_diagram_spec(
            request.text,
            diagram_type=request.diagram_type,
            model=request.model
        )
        mermaid_code = spec_to_mermaid(spec)

        return DiagramResponse(
            title=spec.title,
            description=spec.description,
            diagram_type=spec.diagram_type,
            mermaid=mermaid_code,
            html=generate_html_preview(mermaid_code, spec.title)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/article", response_model=ArticleResponse)
async def create_article_visuals(request: ArticleRequest):
    """Generate multiple diagrams for an article."""
    try:
        visuals = generate_article_visuals(request.text, model=request.model)

        diagrams = []
        for spec in visuals.diagrams:
            mermaid_code = spec_to_mermaid(spec)
            diagrams.append(DiagramResponse(
                title=spec.title,
                description=spec.description,
                diagram_type=spec.diagram_type,
                mermaid=mermaid_code,
                html=generate_html_preview(mermaid_code, spec.title)
            ))

        return ArticleResponse(
            title=visuals.title,
            summary=visuals.summary,
            diagrams=diagrams
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
