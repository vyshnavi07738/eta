from __future__ import annotations

from food_app.config import FOOD_CLASSES

# Typical prepared-food estimates per 100 g: calories, protein, carbs, fat, fiber.
# Preparation, recipe, and portion size can materially change these values.
_VALUES = {
    "apple_pie": (237, 2.4, 34, 11, 1.6), "baby_back_ribs": (292, 20, 0, 23, 0),
    "baklava": (428, 6, 53, 22, 2.5), "beef_carpaccio": (160, 22, 1, 7, 0),
    "beef_tartare": (190, 20, 2, 11, 0), "beet_salad": (110, 3, 12, 6, 3),
    "beignets": (390, 6, 48, 20, 1.5), "bibimbap": (150, 7, 21, 4, 2),
    "bread_pudding": (210, 6, 31, 7, 1), "breakfast_burrito": (210, 10, 20, 10, 2),
    "bruschetta": (190, 5, 28, 6, 2), "caesar_salad": (160, 6, 8, 12, 2),
    "cannoli": (330, 7, 36, 18, 1), "caprese_salad": (170, 10, 5, 12, 1),
    "carrot_cake": (415, 5, 55, 20, 2), "ceviche": (90, 14, 4, 2, 0.5),
    "cheese_plate": (350, 22, 3, 28, 0), "cheesecake": (321, 6, 26, 23, 0.5),
    "chicken_curry": (150, 13, 8, 8, 1.5), "chicken_quesadilla": (280, 17, 22, 14, 1.5),
    "chicken_wings": (290, 24, 5, 19, 0), "chocolate_cake": (370, 5, 52, 17, 2),
    "chocolate_mousse": (225, 4, 24, 13, 2), "churros": (410, 6, 52, 21, 2),
    "clam_chowder": (95, 4, 10, 4, 0.5), "club_sandwich": (240, 14, 23, 10, 2),
    "crab_cakes": (210, 16, 12, 11, 0.5), "creme_brulee": (250, 4, 24, 15, 0),
    "croque_madame": (270, 15, 19, 15, 1), "cup_cakes": (370, 4, 55, 16, 1),
    "deviled_eggs": (220, 12, 2, 18, 0), "donuts": (400, 6, 48, 22, 1.5),
    "dumplings": (210, 9, 29, 6, 1.5), "edamame": (121, 12, 9, 5, 5),
    "eggs_benedict": (220, 12, 12, 13, 1), "escargots": (180, 16, 3, 11, 0),
    "falafel": (330, 13, 32, 18, 5), "filet_mignon": (220, 27, 0, 12, 0),
    "fish_and_chips": (230, 12, 25, 9, 2), "foie_gras": (462, 11, 5, 44, 0),
    "french_fries": (312, 3.4, 41, 15, 3.8), "french_onion_soup": (70, 3, 8, 3, 1),
    "french_toast": (230, 8, 27, 10, 1), "fried_calamari": (175, 15, 8, 9, 0.5),
    "fried_rice": (174, 5, 25, 6, 1.5), "frozen_yogurt": (159, 4, 26, 5, 0),
    "garlic_bread": (350, 9, 42, 16, 2), "gnocchi": (150, 4, 30, 2, 2),
    "greek_salad": (120, 4, 7, 9, 2.5), "grilled_cheese_sandwich": (350, 14, 32, 19, 2),
    "grilled_salmon": (206, 22, 0, 12, 0), "guacamole": (160, 2, 9, 15, 7),
    "gyoza": (220, 8, 25, 9, 1), "hamburger": (250, 17, 20, 12, 1.5),
    "hot_and_sour_soup": (45, 3, 5, 1.5, 0.5), "hot_dog": (290, 11, 23, 18, 1),
    "huevos_rancheros": (150, 8, 13, 7, 2), "hummus": (166, 8, 14, 10, 6),
    "ice_cream": (207, 3.5, 24, 11, 0.7), "lasagna": (135, 9, 13, 5, 1.5),
    "lobster_bisque": (120, 7, 8, 7, 0.5), "lobster_roll_sandwich": (220, 13, 22, 9, 1),
    "macaroni_and_cheese": (164, 6, 20, 7, 1), "macarons": (390, 7, 55, 16, 2),
    "miso_soup": (35, 3, 4, 1, 0.5), "mussels": (172, 24, 7, 4, 0),
    "nachos": (310, 8, 32, 18, 3), "omelette": (154, 11, 1, 12, 0),
    "onion_rings": (411, 5, 39, 27, 3), "oysters": (81, 9, 5, 2, 0),
    "pad_thai": (160, 7, 22, 5, 1.5), "paella": (160, 9, 20, 5, 1),
    "pancakes": (227, 6, 28, 10, 1), "panna_cotta": (240, 3, 20, 17, 0),
    "peking_duck": (337, 19, 1, 28, 0), "pho": (60, 5, 7, 1.5, 0.5),
    "pizza": (266, 11, 33, 10, 2.3), "pork_chop": (231, 25, 0, 14, 0),
    "poutine": (165, 5, 19, 8, 2), "prime_rib": (291, 24, 0, 21, 0),
    "pulled_pork_sandwich": (240, 16, 26, 8, 1.5), "ramen": (90, 5, 12, 2.5, 1),
    "ravioli": (180, 8, 25, 5, 2), "red_velvet_cake": (367, 4, 52, 16, 1),
    "risotto": (166, 4, 25, 5, 1), "samosa": (262, 5, 32, 13, 3),
    "sashimi": (140, 23, 0, 5, 0), "scallops": (111, 21, 5, 1, 0),
    "seaweed_salad": (70, 2, 10, 3, 2), "shrimp_and_grits": (150, 9, 17, 6, 1),
    "spaghetti_bolognese": (140, 8, 17, 5, 2), "spaghetti_carbonara": (190, 8, 22, 8, 1),
    "spring_rolls": (160, 5, 25, 5, 2), "steak": (271, 25, 0, 19, 0),
    "strawberry_shortcake": (260, 4, 38, 11, 1.5), "sushi": (150, 7, 29, 1.5, 1),
    "tacos": (200, 10, 20, 9, 2), "takoyaki": (200, 8, 24, 8, 1),
    "tiramisu": (283, 5, 31, 15, 1), "tuna_tartare": (150, 20, 2, 7, 0),
    "waffles": (291, 8, 33, 14, 1.5),
}

NUTRITION_PER_100G = {
    name: dict(zip(("calories", "protein", "carbs", "fat", "fiber"), _VALUES[name]))
    for name in FOOD_CLASSES
}


def estimate(food_name: str, serving_g: float) -> dict[str, float]:
    if food_name not in NUTRITION_PER_100G:
        raise ValueError(f"No nutrition reference is available for {food_name}.")
    factor = serving_g / 100
    return {key: round(value * factor, 1) for key, value in NUTRITION_PER_100G[food_name].items()}


def display_name(food_name: str) -> str:
    return food_name.replace("_", " ").strip().title()
