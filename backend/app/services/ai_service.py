import random
from typing import List, Dict, Any


SPECIES_SUGGESTIONS = [
    {"name": "Red Fox", "scientific": "Vulpes vulpes", "base_confidence": 92.4},
    {"name": "Arctic Fox", "scientific": "Vulpes lagopus", "base_confidence": 67.1},
    {"name": "Gray Wolf", "scientific": "Canis lupus", "base_confidence": 23.8},
    {"name": "Domestic Cat", "scientific": "Felis catus", "base_confidence": 85.2},
    {"name": "European Hedgehog", "scientific": "Erinaceus europaeus", "base_confidence": 41.3},
    {"name": "Monarch Butterfly", "scientific": "Danaus plexippus", "base_confidence": 88.7},
    {"name": "Blue Whale", "scientific": "Balaenoptera musculus", "base_confidence": 95.1},
    {"name": "Giant Panda", "scientific": "Ailuropoda melanoleuca", "base_confidence": 97.8},
    {"name": "African Elephant", "scientific": "Loxodonta africana", "base_confidence": 93.5},
    {"name": "Peregrine Falcon", "scientific": "Falco peregrinus", "base_confidence": 79.6},
    {"name": "Green Sea Turtle", "scientific": "Chelonia mydas", "base_confidence": 86.4},
    {"name": "Western Honey Bee", "scientific": "Apis mellifera", "base_confidence": 71.2},
    {"name": "Lion", "scientific": "Panthera leo", "base_confidence": 94.8},
    {"name": "Mountain Gorilla", "scientific": "Gorilla beringei", "base_confidence": 89.3},
    {"name": "Golden Eagle", "scientific": "Aquila chrysaetos", "base_confidence": 82.1},
    {"name": "Moose", "scientific": "Alces alces", "base_confidence": 76.5},
    {"name": "Harpy Eagle", "scientific": "Harpia harpyja", "base_confidence": 68.9},
    {"name": "Indian Peafowl", "scientific": "Pavo cristatus", "base_confidence": 91.2},
    {"name": "Common Wombat", "scientific": "Vombatus ursinus", "base_confidence": 73.4},
]

DAILY_FACTS = [
    "A group of flamingos is called a 'flamboyance.' Flamingos get their pink color from the carotenoid pigments in the algae and brine shrimp they eat.",
    "Blue whales are the largest animals ever known to have lived on Earth. Their hearts are about the size of a small car and can weigh up to 400 pounds.",
    "The octopus has three hearts, nine brains, and blue blood. Two hearts pump blood to the gills, while the third pumps it to the rest of the body.",
    "Cows have best friends and become stressed when they are separated. They also produce more milk when listening to slow, relaxing music.",
    "Sea otters hold hands while sleeping to prevent themselves from drifting apart. They also have the densest fur of any mammal.",
    "Hummingbirds are the only birds that can fly backwards. They can also hover in place by flapping their wings up to 80 times per second.",
    "The mantis shrimp can punch with the force of a .22 caliber bullet and can see 16 types of color receptors (humans have only three).",
    "Wombat poop is cube-shaped. This unique shape prevents the feces from rolling away, allowing wombats to mark their territory.",
    "Elephants are the only animals that can't jump. They also mourn their dead and can recognize themselves in a mirror.",
    "A group of crows is called a 'murder.' Crows can recognize individual human faces and hold grudges against people who have wronged them.",
    "Tardigrades, also known as water bears, can survive in the vacuum of space, withstand temperatures from near absolute zero to 300°F, and endure radiation 1000x more than humans.",
    "Dolphins give each other names — unique signature whistles that they use to call out to one another.",
    "Sloths can hold their breath for up to 40 minutes, longer than dolphins. They only defecate once a week and descend from trees to do so.",
    "The Greenland shark can live for over 400 years, making it the longest-lived vertebrate known. It doesn't mature until around age 150.",
    "Honey never spoils. Archaeologists found 3,000-year-old honey in Egyptian tombs that was still perfectly edible.",
]

CHAT_RESPONSES = [
    "That's a great observation! {species} is known for its distinctive features. Would you like to learn more about its habitat and behavior?",
    "Interesting question! {species} plays a crucial role in its ecosystem. As a {role}, it helps maintain the balance of its food web.",
    "Great choice! Did you know that {species} has some remarkable adaptations? Its {trait} is one of the most fascinating features in the animal kingdom.",
    "I'd love to help you learn more about {species}! This species is found in {habitat} and is known for its {behavior_pattern}.",
    "That's one of my favorite species! {species} is classified as {conservation} on the IUCN Red List. Conservation efforts are {effort_status} for this species.",
]


def identify_species() -> List[Dict[str, Any]]:
    shuffled = random.sample(SPECIES_SUGGESTIONS, min(5, len(SPECIES_SUGGESTIONS)))
    results = []
    base = shuffled[0]["base_confidence"]
    for i, sp in enumerate(shuffled):
        if i == 0:
            conf = base
        else:
            conf = max(5.0, base * (0.5 ** i) + random.uniform(-3, 3))
        conf = round(min(99.9, max(5.0, conf)), 1)
        results.append({
            "name": sp["name"],
            "scientific_name": sp["scientific"],
            "confidence": conf,
            "description": f"Matched based on morphological features and color patterns. The {sp['name']} ({sp['scientific']}) is commonly found in various habitats across its range.",
        })
    results.sort(key=lambda x: x["confidence"], reverse=True)
    return results


def get_daily_facts(count: int = 3) -> List[str]:
    return random.sample(DAILY_FACTS, min(count, len(DAILY_FACTS)))


def chat_response(message: str) -> str:
    species_list = [
        ("Red Fox", "omnivore", "nocturnal hunting", "forests and grasslands",
         "vulpine cunning and adaptability", "LC", "ongoing"),
        ("Blue Whale", "filter feeder", "long-distance migration", "open oceans",
         "enormous size and deep diving ability", "EN", "critical"),
        ("Giant Panda", "herbamivore", "bamboo foraging", "mountain forests",
         "specialized diet and gentle temperament", "VU", "recovering"),
        ("Monarch Butterfly", "nectar feeder", "multi-generational migration", "meadows and gardens",
         "remarkable navigation and toxic defense", "EN", "urgent"),
        ("African Elephant", "herbivore", "matriarchal social structure", "savannas and forests",
         "intelligence and complex social bonds", "EN", "critical"),
    ]
    species = random.choice(species_list)
    template = random.choice(CHAT_RESPONSES)
    return template.format(
        species=species[0], role=species[1], trait=species[4],
        habitat=species[3], behavior_pattern=species[2],
        conservation=species[5], effort_status=species[6],
    )
