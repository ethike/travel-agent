import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from graph.travel_graph import graph

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    message: str

@app.get("/")
async def home():
    return FileResponse("static/index.html")

@app.post("/chat")
async def chat(query: Query):
    result = await graph.ainvoke({
        "user_query": query.message,
        "guardrail_ok": False,
        "destinations": [],
        "itinerary": "",
        "final_response": ""
    })
    return {
        "response": result["final_response"],
        "destinations": result.get("destinations", []),
        "guardrail_ok": result.get("guardrail_ok", False)
    }


@app.on_event("startup")
async def on_startup():
    print("\n🌍 Travel Agent disponible sur : http://localhost:8000\n")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)