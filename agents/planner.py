from core.llm_client import llm


def planner_node(state: dict) -> dict:
    print(f"[Planner] Analyse de la requête : {state['user_query']}")

    prompt = f"""
    Extrais tous les lieux mentionnés dans cette requête : villes, régions, îles, pays.
    Réponds UNIQUEMENT avec les noms séparés par des virgules, sans rien ajouter d'autre.

    Requête : {state['user_query']}
    """
    response = llm.invoke(prompt)
    destinations = [d.strip() for d in response.content.split(",")]

    print(f"[Planner] Destinations extraites : {destinations}")
    return {"destinations": destinations}


def aggregator_node(state: dict) -> dict:
    print("[Aggregator] Rédaction de la réponse finale...")

    prompt = f"""
    L'utilisateur a demandé : {state['user_query']}

    --- ITINÉRAIRE COMPLET ---
    {state.get('itinerary', 'Non disponible')}

    Rédige une réponse finale claire et bien structurée en français.
    L'itinéraire contient déjà les informations de météo, budget, transport et activités.
    Présente-les de façon synthétique et agréable à lire pour l'utilisateur.
    """
    response = llm.invoke(prompt)

    print("[Aggregator] Réponse finale générée ✓")
    return {"final_response": response.content}


def route_after_planner(state: dict) -> str:
    if state.get("itinerary"):
        print("[Planner] Itinéraire reçu → agrégation")
        return "aggregate"
    print("[Planner] Pas d'itinéraire → lancement itinerary_subgraph")
    return "itinerary"
