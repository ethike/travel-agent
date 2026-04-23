from core.llm_client import llm

def guardrails_node(state: dict) -> dict:
    prompt = f"""
    Tu es un contrôleur de requêtes pour une application de conseils voyage.
    La requête suivante est-elle liée au voyage, tourisme ou météo ?
    Réponds UNIQUEMENT par OUI ou NON, sans rien ajouter d'autre.
    
    Requête : {state['user_query']}
    """
    response = llm.invoke(prompt)
    guardrail_ok = "OUI" in response.content.upper()

    print(f"[Guardrails] Requête valide : {guardrail_ok}")
    return {"guardrail_ok": guardrail_ok}  # ← uniquement ce que je modifie