import asyncio
from graph.travel_graph import graph


async def run(user_input: str):
    print(f"\n{'='*50}")
    print(f"Question : {user_input}")
    print(f"{'='*50}\n")

    result = await graph.ainvoke({
        "user_query": user_input,
        "guardrail_ok": False,
        "destinations": [],
        "itinerary": "",
        "final_response": ""
    })

    print(f"\n{'='*50}")
    print("RÉPONSE FINALE :")
    print(f"{'='*50}")
    print(result["final_response"])


if __name__ == "__main__":
    # Test 1 : requête valide
    asyncio.run(run("Je veux partir 5 jours à Rome en juin, quel est le budget et que faire ?"))

    # Test 2 : requête hors-sujet
    asyncio.run(run("Qui a gagné la coupe du monde 2022 ?"))
