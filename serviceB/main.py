import os
import random
import asyncio
from fastapi import FastAPI, HTTPException

app = FastAPI()

recommended  = {"recommendations": [
            {"id": 201, "title": "Inception", "description": "A thief who steals corporate secrets..."},
            {"id": 202, "title": "Interstellar", "description": "A team of explorers travel through a wormhole..."},
            {"id": 203, "title": "The Dark Knight", "description": "When the menace known as the Joker..."},
            {"id": 204, "title": "Tenet", "description": "A secret agent embarks on a dangerous..."},
        ]}

@app.get("/recommendations")
async def get_recommendations():
    #simulating a 20% failure rate
    chaos_mode = True

    if chaos_mode:
        #simulating a 20% failure rate
        if random.random() < 0.20:
            print("Service B is not available. Please try again later.")
            raise HTTPException(status_code=503, detail="Service Unavailable")
        print("succedeed")
        #simulate a 5-10 second delay
        jitter = random.uniform(1.0, 5.0)
        print(f"simulated delay: {jitter}")
        await asyncio.sleep(jitter)

    #standard response
    return recommended