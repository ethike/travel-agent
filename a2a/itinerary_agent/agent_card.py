AGENT_CARD = {
    "name": "ItineraryAgent",
    "description": (
        "Génère un programme de voyage jour par jour, en combinant météo, attractions "
        "touristiques, activités réservables et options de transport entre les destinations."
    ),
    "url": "http://localhost:8002",
    "version": "1.0.0",
    "capabilities": {"streaming": False},
    "skills": [
        {
            "id": "build_itinerary",
            "name": "Construire un itinéraire",
            "description": (
                "À partir d'une requête en langage naturel (destinations, dates, budget optionnel), "
                "retourne un itinéraire structuré jour par jour avec activités, météo et transports."
            ),
            "inputModes": ["text"],
            "outputModes": ["text"],
        }
    ],
}
