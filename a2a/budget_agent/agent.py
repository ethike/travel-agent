import json
from core.llm_client import llm
from mcp_server.tools.flights import search_flights
from mcp_server.tools.hotels import search_hotels
from mcp_server.tools.cost_index import get_city_cost_index


def _extract_params(user_message: str) -> dict:
    prompt = f"""
    Extrais les informations de voyage depuis ce message.
    Réponds UNIQUEMENT avec un objet JSON valide contenant ces champs :
    - "origin": ville de départ (string)
    - "destinations": liste de villes de destination (list of strings)
    - "departure_date": date de départ au format YYYY-MM-DD (estime une date proche si non précisée)
    - "return_date": date de retour au format YYYY-MM-DD, ou null si non précisée
    - "adults": nombre d'adultes (integer, défaut 1)

    Message : {user_message}
    """
    response = llm.invoke(prompt)
    content = response.content.strip()
    if content.startswith("```"):
        content = content.split("```")[1].lstrip("json").strip()
    return json.loads(content)


def run_budget_agent(user_message: str) -> str:
    print(f"[BudgetAgent] Message reçu : {user_message}")

    params = _extract_params(user_message)
    print(f"[BudgetAgent] Paramètres extraits : {params}")

    budget_data: dict = {}

    for dest in params["destinations"]:
        # Vols
        try:
            budget_data[f"vols_{dest}"] = search_flights(
                origin=params["origin"],
                destination=dest,
                departure_date=params["departure_date"],
                adults=params.get("adults", 1),
                return_date=params.get("return_date"),
            )
        except Exception as e:
            budget_data[f"vols_{dest}"] = {"erreur": str(e)}

        # Hôtels
        try:
            check_out = params.get("return_date") or params["departure_date"]
            budget_data[f"hotels_{dest}"] = search_hotels(
                city=dest,
                check_in=params["departure_date"],
                check_out=check_out,
                adults=params.get("adults", 1),
            )
        except Exception as e:
            budget_data[f"hotels_{dest}"] = {"erreur": str(e)}

        # Coût de la vie
        try:
            budget_data[f"cout_{dest}"] = get_city_cost_index(dest)
        except Exception as e:
            budget_data[f"cout_{dest}"] = {"erreur": str(e)}

    synthesis_prompt = f"""
    L'utilisateur demande : {user_message}

    Voici les données collectées en temps réel :
    {json.dumps(budget_data, ensure_ascii=False, indent=2)}

    Génère une estimation budgétaire claire et structurée en français avec :
    - Prix des vols (meilleure offre trouvée)
    - Prix des hébergements (fourchette basse/haute par nuit)
    - Budget journalier estimé (repas, transports locaux, activités)
    - Budget total estimé pour le séjour

    Sois concis, pratique et oriente le voyageur vers les meilleures options.
    """

    result = llm.invoke(synthesis_prompt)
    print("[BudgetAgent] Estimation générée ✓")
    return result.content
