"""
Movie Recommendation Generator

Generates structured movie recommendations using OpenAI with Pydantic validation.
"""

import os
from typing import Optional, Literal

from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError
from dotenv import load_dotenv

load_dotenv()


class MovieRecommendation(BaseModel):
    """Structured movie recommendation."""

    title: str = Field(..., min_length=1, max_length=100)
    genre: Literal["action", "comedy", "drama", "sci-fi", "thriller", "horror", "romance"]
    year: int = Field(..., ge=1900, le=2025)
    rating: float = Field(..., ge=0.0, le=10.0)
    synopsis: str = Field(..., min_length=10, max_length=500)
    director: Optional[str] = None
    lead_actor: Optional[str] = None


def get_recommendation(client: OpenAI, query: str) -> MovieRecommendation:
    """Get a movie recommendation from the LLM."""

    completion = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are a movie recommendation expert. Provide accurate movie recommendations with ratings and details."
            },
            {
                "role": "user",
                "content": query
            }
        ],
        response_format=MovieRecommendation
    )

    return completion.choices[0].message.parsed


def main():
    """Run the movie recommender."""

    client = OpenAI()

    print("=" * 60)
    print("Movie Recommendation Generator")
    print("=" * 60)
    print()

    queries = [
        "Recommend a sci-fi movie for a relaxing weekend",
        "I want an action thriller with a strong female lead",
        "Suggest a comedy suitable for family viewing"
    ]

    for query in queries:
        print(f"Query: {query}")
        print("-" * 40)

        try:
            recommendation = get_recommendation(client, query)
            print(f"Title: {recommendation.title} ({recommendation.year})")
            print(f"Genre: {recommendation.genre}")
            print(f"Rating: {recommendation.rating}/10")
            print(f"Synopsis: {recommendation.synopsis}")
            if recommendation.director:
                print(f"Director: {recommendation.director}")
            if recommendation.lead_actor:
                print(f"Lead Actor: {recommendation.lead_actor}")
        except ValidationError as e:
            print(f"Validation error: {e}")
        except Exception as e:
            print(f"Error: {e}")

        print()


if __name__ == "__main__":
    main()
