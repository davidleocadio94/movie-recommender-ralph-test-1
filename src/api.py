"""
FastAPI Web Layer for Movie Recommendation Generator

Exposes the movie recommendation functionality via REST API.
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError
from openai import OpenAI

from src.main import MovieRecommendation, get_recommendation

# Create FastAPI app instance
app = FastAPI(
    title="Movie Recommendation API",
    description="Get AI-powered movie recommendations via REST API",
    version="1.0.0"
)

# Configure CORS - allow all origins for demo
# Production would restrict to specific domains
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="src/static"), name="static")


class RecommendRequest(BaseModel):
    """Request model for movie recommendation."""
    query: str = Field(..., min_length=1, max_length=500, description="Movie recommendation query")


@app.get("/", include_in_schema=False)
async def read_root():
    """Serve the HTML frontend."""
    return FileResponse("src/static/index.html")


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post(
    "/recommend",
    response_model=MovieRecommendation,
    tags=["Recommendations"],
    summary="Get a movie recommendation",
    description="Get an AI-powered movie recommendation based on your query"
)
async def recommend_movie(request: RecommendRequest):
    """
    Get a movie recommendation based on the provided query.

    - **query**: Your movie recommendation request (e.g., "Recommend a sci-fi movie")

    Returns structured movie recommendation with title, genre, year, rating, and synopsis.
    """
    try:
        # Create OpenAI client (reads OPENAI_API_KEY from environment)
        client = OpenAI()

        # Get recommendation using existing logic
        recommendation = get_recommendation(client, request.query)

        return recommendation

    except ValidationError as e:
        # Pydantic validation error
        raise HTTPException(status_code=422, detail=f"Validation error: {str(e)}")
    except Exception as e:
        # General error (e.g., OpenAI API error, missing API key)
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
