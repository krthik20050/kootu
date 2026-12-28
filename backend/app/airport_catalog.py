"""Canonical COK selection names, also exported to the frontend through OpenAPI."""

from typing import Literal

Terminal = Literal["COK T1", "COK T3"]
Destination = Literal[
    "Thiruvananthapuram Central",
    "Aluva Metro",
    "Edappally Metro",
    "Vyttila Hub",
    "Thrissur Railway Station",
    "Angamaly Railway Station",
    "Ernakulam Junction",
    "Ernakulam Town",
    "Kalamassery Metro",
    "Fort Kochi Water Metro",
    "Kakkanad Water Metro",
]

# WGS84 landmark centres, not taxi bays. See docs/AIRPORT_DATA.md.
POINTS = {
    "COK T1": (10.15508, 76.38979),
    "COK T3": (10.15731, 76.39591),
    "Thiruvananthapuram Central": (8.48664, 76.95214),
    "Aluva Metro": (10.1101, 76.34952),
    "Edappally Metro": (10.02549, 76.30799),
    "Vyttila Hub": (9.9688, 76.32175),
    "Thrissur Railway Station": (10.51602, 76.20844),
    "Angamaly Railway Station": (10.18357, 76.37774),
    "Ernakulam Junction": (9.969, 76.29095),
    "Ernakulam Town": (9.99166, 76.28636),
    "Kalamassery Metro": (10.05854, 76.32217),
    "Fort Kochi Water Metro": (9.96834, 76.24314),
    "Kakkanad Water Metro": (9.99245, 76.3513),
}
