import os
import time

import httpx
import pybreaker
from fastapi import FastAPI

app = FastAPI()

# after 3 failures
# 10 seconds to reset
circuit_breaker = pybreaker.CircuitBreaker(fail_max=5, reset_timeout=5)
# service B URL
SERVICE_B_URL = "http://127.0.0.1:8002"

# graceful degradation fallback
# if Service B is not reachable
# or if the circuit breaker is open
TRENDING_MOVIES_FALLBACK = [
    {"id": 998, "title": "The Lord Of The Rings", "description": "One ring to rule them all, one ring to find them..."},
    {"id": 999, "title": "Star Wars", "description": "A description in a galaxy far far away"}
]

# mock database for movies
# Updated mock database
MOVIE_DATABASE = {
    1: {
        "title": "The Matrix",
        "description": "Metal vel'koz attack 1/0 wizard"
    },
    2: {
        "title": "Blade Runner 2049",
        "description": "A young blade runner's discovery of a long-buried secret leads him to track down former blade runner Rick Deckard."
    },
    3: {
        "title": "The Dark Knight",
        "description": "When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests."
    },
    4: {
        "title": "Inception",
        "description": "A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task."
    },
    5: {
        "title": "Interstellar",
        "description": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival."
    }
}
failures = 0
disabled_until = 0


async def fetch_recommendations_from_service_b():
    global failures, disabled_until

    if time.time() < disabled_until:
        raise RuntimeError("Service temporarily disabled")

    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(f"{SERVICE_B_URL}/recommendations")
            response.raise_for_status()
            failures = 0
            return response.json().get("recommendations", [])
    except Exception as e:
        failures += 1
        if failures >= 3:
            print("You lost everything")
            disabled_until = time.time() + 10
            failures = 0
        raise e



@app.get("/movies/{movie_id}")
async def get_movie_details(movie_id: int):
    # get movie details from database
    movie = MOVIE_DATABASE.get(movie_id, {"title": "Unknown", "description": "Not found"})

    # attempt to fetch recommendations from Service B
    try:
        recommendations = await fetch_recommendations_from_service_b()
        movie["recommendations"] = recommendations
        movie["status"] = "Healthy"

    except (httpx.RequestError, httpx.HTTPStatusError, pybreaker.CircuitBreakerError):
        # if service B is not reachable,
        # or if the circuit breaker is open, return a fallback list of movies
        movie["recommendations"] = TRENDING_MOVIES_FALLBACK
        movie["status"] = "Degraded - Showing Fallback Recommendations"

    return movie
