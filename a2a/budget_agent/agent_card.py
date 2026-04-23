AGENT_CARD = {
    "name": "BudgetAgent",
    "description": (
        "Estime le budget complet d'un voyage : recherche les prix des vols et des hôtels "
        "en temps réel, et calcule le coût de la vie journalier pour chaque destination."
    ),
    "url": "http://localhost:8001",
    "version": "1.0.0",
    "capabilities": {"streaming": False},
    "skills": [
        {
            "id": "estimate_budget",
            "name": "Estimer le budget voyage",
            "description": (
                "À partir d'une requête en langage naturel (destinations, dates, nombre de "
                "voyageurs), retourne une estimation budgétaire structurée : vols, hébergement, "
                "budget journalier et total estimé."
            ),
            "inputModes": ["text"],
            "outputModes": ["text"],
        }
    ],
}
