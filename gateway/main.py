import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI()

MOVIE_SERVICE_URL = "http://127.0.0.1:8001"

@app.get("/api/movies/{movie_id}")
async def route_to_movie_service(movie_id: int):
    #the gateway will wait for 5 seconds for a response from Service A
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            #make a GET request to Service A
            response = await client.get(f"{MOVIE_SERVICE_URL}/movies/{movie_id}")
            #raise an exception if the response is not successful
            response.raise_for_status()
            #return the response JSON
            return response.json()
        except httpx.RequestError:
            #if service A is not reachable, return a 502 Bad Gateway error
            raise HTTPException(status_code=502, detail="Gateway Error: Services unavailable.")