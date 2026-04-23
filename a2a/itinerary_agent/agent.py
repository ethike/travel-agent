import json
from core.llm_client import llm
from mcp_server.tools.weather import get_weather
from mcp_server.tools.tourism import get_tourism_info
from mcp_server.tools.activities import search_activities
from mcp_server.tools.transport import get_transport_options


def _extract_params(user_message: str) -> dict:
    prompt = f"""
    Extrais les informations de voyage depuis ce message.
    Réponds UNIQUEMENT avec un objet JSON valide contenant ces champs :
    - "destinations": liste ordonnée de villes à visiter (list of strings)
    - "origin": ville de départ (string)
    - "duration_days": durée totale du voyage en jours (integer, estime si non précisé)
    - "month": mois du voyage en français (string, ex: "juillet"), ou null si non précisé
    - "budget_info": résumé du budget disponible si mentionné (string ou null)

    Message : {user_message}
    """
    response = llm.invoke(prompt)
    content = response.content.strip()
    if content.startswith("```"):
        content = content.split("```")[1].lstrip("json").strip()
    return json.loads(content)


def run_itinerary_agent(user_message: str) -> str:
    print(f"[ItineraryAgent] Message reçu : {user_message}")

    params = _extract_params(user_message)
    print(f"[ItineraryAgent] Paramètres extraits : {params}")

    context: dict = {}

    for dest in params["destinations"]:
        # Météo
        try:
            context[f"meteo_{dest}"] = get_weather(dest)
        except Exception as e:
            context[f"meteo_{dest}"] = {"erreur": str(e)}

        # Attractions
        try:
            context[f"tourisme_{dest}"] = get_tourism_info(dest)
        except Exception as e:
            context[f"tourisme_{dest}"] = {"erreur": str(e)}

        # Activités
        try:
            context[f"activites_{dest}"] = search_activities(dest, month=params.get("month"))
        except Exception as e:
            context[f"activites_{dest}"] = {"erreur": str(e)}

    # Transport entre les villes si plusieurs destinations
    destinations = params["destinations"]
    all_cities = [params["origin"]] + destinations
    for i in range(len(all_cities) - 1):
        key = f"transport_{all_cities[i]}_vers_{all_cities[i+1]}"
        try:
            context[key] = get_transport_options(all_cities[i], all_cities[i+1])
        except Exception as e:
            context[key] = {"erreur": str(e)}

    budget_section = (
        f"\nBudget disponible : {params['budget_info']}" if params.get("budget_info") else ""
    )

    synthesis_prompt = f"""
    L'utilisateur demande : {user_message}
    {budget_section}

    Voici les données collectées en temps réel :
    {json.dumps(context, ensure_ascii=False, indent=2)}

    Génère un itinéraire voyage complet et structuré en français, organisé jour par jour.
    Pour chaque journée, propose : matin / après-midi / soirée avec des activités concrètes.
    Intègre :
    - Les conditions météo pour adapter les suggestions (plein air si beau, musées si pluie)
    - Les options de transport entre les villes avec durées estimées
    - Des conseils pratiques (réservations conseillées, meilleur moment pour visiter)
    - Si un budget est fourni, calibre les recommandations en conséquence

    Durée totale : {params.get('duration_days', 'à déterminer')} jours.
    """

    result = llm.invoke(synthesis_prompt)
    print("[ItineraryAgent] Itinéraire généré ✓")
    return result.content
