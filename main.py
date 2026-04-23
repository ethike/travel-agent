from graph.travel_graph import graph


def run(user_input: str):
    print(f"\n{'='*50}")
    print(f"Question : {user_input}")
    print(f"{'='*50}\n")

    result = graph.invoke({
        "user_query": user_input,
        "destinations": [],
        "weather_data": {},
        "tourism_data": {},
        "guardrail_ok": False,
        "final_response": ""
    })

    print(f"\n{'='*50}")
    print("RÉPONSE FINALE :")
    print(f"{'='*50}")
    print(result["final_response"])

# Test 1 : requête valide
run("Je veux partir en voyage, que me conseilles-tu entre Paris et Rome ? Quel temps fait-il là-bas ?")

# Test 2 : requête hors-sujet
run("Qui a gagné la coupe du monde 2022 ?")