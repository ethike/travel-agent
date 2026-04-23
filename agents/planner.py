from core.llm_client import llm

def planner_node(state: dict) -> dict:
    print(f"[Planner] Analyse de la requête : {state['user_query']}")

    prompt_extract = f"""
    Extrais uniquement les noms de villes ou de pays mentionnés dans cette requête.
    Réponds UNIQUEMENT avec les noms séparés par des virgules, sans rien ajouter d'autre.
    
    Requête : {state['user_query']}
    """
    response = llm.invoke(prompt_extract)
    destinations = [d.strip() for d in response.content.split(",")]

    print(f"[Planner] Destinations extraites : {destinations}")
    return {"destinations": destinations}  # ← uniquement ce que je modifie


def aggregator_node(state: dict) -> dict:
    print("[Planner] Agrégation des résultats...")

    prompt_final = f"""
    L'utilisateur a demandé : {state['user_query']}

    --- ITINÉRAIRE (généré par ItineraryAgent) ---
    {state.get('itinerary', 'Non disponible')}

    --- BUDGET ESTIMÉ (généré par BudgetAgent) ---
    {state.get('budget_result', 'Non disponible')}

    --- DONNÉES MÉTÉO ---
    {state['weather_data']}

    --- ATTRACTIONS TOURISTIQUES ---
    {state['tourism_data']}

    Rédige une réponse finale synthétique en français qui présente :
    1. L'itinéraire jour par jour
    2. Le budget récapitulatif
    3. Les conditions météo à anticiper
    Ne répète pas les informations inutilement. Sois clair, pratique et bien structuré.
    """
    response = llm.invoke(prompt_final)

    print("[Planner] Réponse finale générée ✓")
    return {"final_response": response.content}  # ← uniquement ce que je modifie