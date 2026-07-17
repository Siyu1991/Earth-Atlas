import uuid
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import (
    User, Species, Observation, Relationship, Achievement,
    Mission, UserMission, Post, Comment, KnowledgeGraphNode,
    KnowledgeGraphEdge, UserAchievement,
)
from app.core.security import hash_password


def generate_id() -> str:
    return str(uuid.uuid4())


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        existing = db.query(User).first()
        if existing:
            print("Database already seeded.")
            return

        print("Seeding database...")

        # ── Users ──
        user_ids = [generate_id() for _ in range(8)]
        users_data = [
            (user_ids[0], "alice@example.com", "alice_explorer", "Alice Explorer",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=alice",
             "Passionate naturalist exploring ecosystems worldwide.", "alice123"),
            (user_ids[1], "bob@example.com", "bob_naturalist", "Bob Naturalist",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=bob",
             "Marine biologist and underwater photographer.", "bob123"),
            (user_ids[2], "carol@example.com", "carol_wildlife", "Carol Wildlife",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=carol",
             "Wildlife conservation specialist.", "carol123"),
            (user_ids[3], "dave@example.com", "dave_birder", "Dave Birder",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=dave",
             "Birdwatcher with 500+ species logged.", "dave123"),
            (user_ids[4], "eve@example.com", "eve_botanist", "Eve Botanist",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=eve",
             "Botanical researcher and plant illustrator.", "eve123"),
            (user_ids[5], "frank@example.com", "frank_hiker", "Frank Hiker",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=frank",
             "Mountain hiker and alpine flora enthusiast.", "frank123"),
            (user_ids[6], "grace@example.com", "grace_safaris", "Grace Safaris",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=grace",
             "Safari guide in East Africa.", "grace123"),
            (user_ids[7], "henry@example.com", "henry_researcher", "Henry Researcher",
             "https://api.dicebear.com/7.x/avataaars/svg?seed=henry",
             "Zoology researcher at the Natural History Museum.", "henry123"),
        ]
        for uid, email, uname, dname, avatar, bio, pw in users_data:
            db.add(User(
                id=uid, email=email, username=uname, display_name=dname,
                avatar_url=avatar, bio=bio,
                password_hash=hash_password(pw),
                auth_provider="email", level=random.randint(1, 15),
                xp=random.randint(100, 5000),
                total_observations=random.randint(5, 80),
                latitude=random.uniform(-60, 70),
                longitude=random.uniform(-180, 180),
                is_active=True,
            ))

        # ── Species ──
        species_data = [
            ("Vulpes vulpes", "Red Fox", "赤狐", "Animalia", "Chordata", "Mammalia", "Carnivora", "Canidae", "Vulpes", "LC",
             "The red fox is the largest of the true foxes and one of the most widely distributed members of the order Carnivora.",
             "Forests, grasslands, mountains, deserts, and suburban areas", "Omnivore", "Solitary and territorial; crepuscular activity",
             "3-4 years", 51.5, -0.1, 892),
            ("Balaenoptera musculus", "Blue Whale", "蓝鲸", "Animalia", "Chordata", "Mammalia", "Cetacea", "Balaenopteridae", "Balaenoptera", "EN",
             "The blue whale is a marine mammal and the largest animal known to have ever existed.",
             "Open ocean, all major oceans", "Krill", "Solitary or in pairs; migrates long distances",
             "80-90 years", 36.0, -122.0, 156),
            ("Danaus plexippus", "Monarch Butterfly", "帝王蝶", "Animalia", "Arthropoda", "Insecta", "Lepidoptera", "Nymphalidae", "Danaus", "EN",
             "Known for its long-distance annual migration across North America.",
             "Meadows, fields, gardens", "Milkweed nectar", "Migratory; forms dense clusters in overwintering sites",
             "2-6 weeks (migratory generation up to 8 months)", 38.0, -97.0, 1243),
            ("Ailuropoda melanoleuca", "Giant Panda", "大熊猫", "Animalia", "Chordata", "Mammalia", "Carnivora", "Ursidae", "Ailuropoda", "VU",
             "The giant panda is a bear native to central China, known for its distinctive black and white coat.",
             "Broadleaf and coniferous forests with dense bamboo", "Bamboo (99% of diet)", "Solitary; territorial",
             "20 years in wild, 30+ in captivity", 30.5, 103.0, 2891),
            ("Loxodonta africana", "African Elephant", "非洲象", "Animalia", "Chordata", "Mammalia", "Proboscidea", "Elephantidae", "Loxodonta", "EN",
             "The African bush elephant is the largest living terrestrial animal.",
             "Savannas, forests, deserts, marshes", "Herbivore - grasses, leaves, bark",
             "Matriarchal herds; highly social and intelligent", "60-70 years", 0.0, 25.0, 1067),
            ("Falco peregrinus", "Peregrine Falcon", "游隼", "Animalia", "Chordata", "Aves", "Falconiformes", "Falconidae", "Falco", "LC",
             "The peregrine falcon is the fastest bird, reaching speeds over 320 km/h in dives.",
             "Cliffs, cities, open country", "Birds (caught in flight)",
             "Territorial; nests on cliff ledges or tall structures", "15-20 years", 51.5, -0.1, 734),
            ("Chelonia mydas", "Green Sea Turtle", "绿海龟", "Animalia", "Chordata", "Reptilia", "Testudines", "Cheloniidae", "Chelonia", "EN",
             "One of the largest sea turtles, found in tropical and subtropical seas worldwide.",
             "Tropical and subtropical oceans, nesting on sandy beaches",
             "Herbivore as adults (seagrass, algae)", "Nests in colonies; migrates between feeding and nesting grounds",
             "60-70 years", 25.0, -77.0, 489),
            ("Apis mellifera", "Western Honey Bee", "西方蜜蜂", "Animalia", "Arthropoda", "Insecta", "Hymenoptera", "Apidae", "Apis", "DD",
             "The western honey bee is the most important pollinator for agriculture globally.",
             "Meadows, gardens, forests worldwide", "Nectar and pollen",
             "Eusocial colonies with queen, workers, and drones", "3-5 years (queen)", 48.0, 2.0, 3456),
            ("Canis lupus", "Gray Wolf", "灰狼", "Animalia", "Chordata", "Mammalia", "Carnivora", "Canidae", "Canis", "LC",
             "The gray wolf is the largest extant member of the family Canidae.",
             "Forests, tundra, mountains, grasslands", "Carnivore - deer, elk, bison",
             "Pack animals with complex social structure", "6-8 years", 64.0, -153.0, 678),
            ("Panthera leo", "Lion", "狮子", "Animalia", "Chordata", "Mammalia", "Carnivora", "Felidae", "Panthera", "VU",
             "The lion is a large cat of the genus Panthera, native to Africa and India.",
             "Grasslands, savannas, dense bush", "Carnivore - wildebeest, zebra, antelope",
             "Social; lives in prides", "10-14 years", -2.0, 35.0, 1543),
            ("Gorilla beringei", "Mountain Gorilla", "山地大猩猩", "Animalia", "Chordata", "Mammalia", "Primates", "Hominidae", "Gorilla", "EN",
             "The mountain gorilla is a subspecies of the eastern gorilla.",
             "Cloud forests and bamboo forests at 2,200-4,300m altitude",
             "Herbivore - leaves, stems, fruit, buds", "Lives in groups of 5-30; led by silverback male",
             "35-40 years", -1.0, 29.5, 1102),
            ("Heliconius erato", "Red Passion Flower Heliconian", "红翅蝶", "Animalia", "Arthropoda", "Insecta", "Lepidoptera", "Nymphalidae", "Heliconius", "LC",
             "Known for Müllerian mimicry with Heliconius melpomene.",
             "Tropical rainforests of Central and South America",
             "Nectar, pollen, and passion fruit vine leaves",
             "Long-lived for butterflies (up to 6 months)", "6 months", 5.0, -60.0, 234),
            ("Hippopotamus amphibius", "Hippopotamus", "河马", "Animalia", "Chordata", "Mammalia", "Artiodactyla", "Hippopotamidae", "Hippopotamus", "VU",
             "The hippopotamus is a large, mostly herbivorous mammal native to sub-Saharan Africa.",
             "Rivers, lakes, wetlands", "Herbivore - mainly grasses",
             "Semi-aquatic; territorial in water", "40-50 years", -2.0, 32.0, 789),
            ("Aquila chrysaetos", "Golden Eagle", "金雕", "Animalia", "Chordata", "Aves", "Accipitriformes", "Accipitridae", "Aquila", "LC",
             "One of the best-known birds of prey in the Northern Hemisphere.",
             "Mountains, cliffs, open moorland", "Carnivore - rabbits, hares, marmots",
             "Territorial; builds large nests on cliffs", "30 years", 40.0, 45.0, 567),
            ("Chinchilla lanigera", "Long-tailed Chinchilla", "长尾龙猫", "Animalia", "Chordata", "Mammalia", "Rodentia", "Chinchillidae", "Chinchilla", "EN",
             "A small rodent native to the Andes mountains in South America.",
             "Rocky, arid areas of the Andes at 3,000-5,000m",
             "Herbivore - grasses, leaves, seeds", "Nocturnal; lives in colonies",
             "10-20 years", -15.0, -70.0, 156),
            ("Pavo cristatus", "Indian Peafowl", "蓝孔雀", "Animalia", "Chordata", "Aves", "Galliformes", "Phasianidae", "Pavo", "LC",
             "The Indian peafowl is best known for the male's extravagant tail feathers.",
             "Deciduous forests, farmlands, villages",
             "Omnivore - seeds, insects, small reptiles",
             "Males display elaborate tail feathers for courtship", "15-20 years", 20.0, 78.0, 1834),
            ("Alces alces", "Moose", "驼鹿", "Animalia", "Chordata", "Mammalia", "Artiodactyla", "Cervidae", "Alces", "LC",
             "The moose is the largest extant species in the deer family.",
             "Boreal forests and mixed deciduous forests",
             "Herbivore - aquatic plants, twigs, bark",
             "Solitary; highly territorial males during rut", "15-25 years", 62.0, 15.0, 890),
            ("Dendrobates tinctorius", "Dyeing Poison Dart Frog", "染色箭毒蛙", "Animalia", "Chordata", "Amphibia", "Anura", "Dendrobatidae", "Dendrobates", "LC",
             "Brightly colored frogs native to the Amazon rainforest.",
             "Tropical rainforest floor, near streams",
             "Insects - ants, mites, small beetles",
             "Territorial; males carry tadpoles to water", "10-15 years", -3.0, -60.0, 345),
            ("Vombatus ursinus", "Common Wombat", "袋熊", "Animalia", "Chordata", "Mammalia", "Diprotodontia", "Vombatidae", "Vombatus", "LC",
             "The common wombat is a marsupial found in southeastern Australia.",
             "Forests, woodlands, grasslands, alpine areas",
             "Herbivore - grasses, sedges, bark, roots",
             "Nocturnal; lives in burrow systems called warrens", "15 years", -37.0, 145.0, 678),
            ("Harpia harpyja", "Harpy Eagle", "角雕", "Animalia", "Chordata", "Aves", "Accipitriformes", "Accipitridae", "Harpia", "VU",
             "One of the largest and most powerful eagles in the world.",
             "Lowland tropical rainforests", "Carnivore - sloths, monkeys, macaws",
             "Solitary; mates for life", "25-35 years", 9.0, -80.0, 234),
        ]

        species_ids = [generate_id() for _ in range(len(species_data))]
        for i, sd in enumerate(species_data):
            (sci, cn, cnzh, k, ph, cl, ordr, fam, gen, cs,
             desc, hab, diet, beh, life, lat, lng, obs) = sd
            db.add(Species(
                id=species_ids[i], scientific_name=sci, common_name=cn,
                common_name_zh=cnzh, kingdom=k, phylum=ph, class_name=cl,
                order_name=ordr, family=fam, genus=gen,
                conservation_status=cs, description=desc, habitat=hab,
                diet=diet, behavior=beh, lifespan=life,
                image_url=f"https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/{cn.replace(' ', '_')}.jpg/320px-{cn.replace(' ', '_')}.jpg",
                latitude=lat, longitude=lng, observation_count=obs,
                is_featured=i < 5,
            ))

        db.commit()

        # ── Observations ──
        obs_locations = [
            (51.5074, -0.1278, "London, UK"),
            (48.8566, 2.3522, "Paris, France"),
            (40.7128, -74.0060, "New York, USA"),
            (-33.8688, 151.2093, "Sydney, Australia"),
            (1.3521, 103.8198, "Singapore"),
            (35.6762, 139.6503, "Tokyo, Japan"),
            (-22.9068, -43.1729, "Rio de Janeiro, Brazil"),
            (55.7558, 37.6173, "Moscow, Russia"),
            (-1.2921, 36.8219, "Nairobi, Kenya"),
            (30.0444, 31.2357, "Cairo, Egypt"),
            (34.0522, -118.2437, "Los Angeles, USA"),
            (52.5200, 13.4050, "Berlin, Germany"),
            (19.4326, -99.1332, "Mexico City, Mexico"),
            (-34.6037, -58.3816, "Buenos Aires, Argentina"),
            (28.6139, 77.2090, "New Delhi, India"),
            (39.9042, 116.4074, "Beijing, China"),
            (-37.8136, 144.9631, "Melbourne, Australia"),
            (37.7749, -122.4194, "San Francisco, USA"),
            (59.3293, 18.0686, "Stockholm, Sweden"),
            (25.2048, 55.2708, "Dubai, UAE"),
            (64.1466, -21.9426, "Reykjavik, Iceland"),
            (-4.4419, 15.2663, "Kinshasa, DRC"),
            (41.0082, 28.9784, "Istanbul, Turkey"),
            (33.8688, 151.2093, "Sydney, AU"),
            (22.3193, 114.1694, "Hong Kong"),
            (47.6062, -122.3321, "Seattle, USA"),
            (13.7563, 100.5018, "Bangkok, Thailand"),
            (38.7223, -9.1393, "Lisbon, Portugal"),
            (46.2044, 6.1432, "Geneva, Switzerland"),
            (35.1796, 33.3823, "Nicosia, Cyprus"),
            (-33.4489, -70.6693, "Santiago, Chile"),
            (41.3851, 2.1734, "Barcelona, Spain"),
            (50.1109, 8.6821, "Frankfurt, Germany"),
            (3.1390, 101.6869, "Kuala Lumpur, Malaysia"),
            (39.7392, -104.9903, "Denver, USA"),
            (-8.3405, 115.0920, "Bali, Indonesia"),
            (57.7089, 11.9746, "Gothenburg, Sweden"),
            (36.2048, 138.2529, "Nagano, Japan"),
            (45.4642, 9.1900, "Milan, Italy"),
            (12.9716, 77.5946, "Bangalore, India"),
        ]

        weathers = ["Sunny", "Cloudy", "Partly Cloudy", "Rainy", "Foggy", "Windy", "Clear"]
        note_templates = [
            "Spotted this beautiful {} in its natural habitat.",
            "Amazing find today! This {} was very active.",
            "First time seeing a {} in the wild!",
            "Photographed this {} at dawn near the riverbank.",
            "Found traces of a {} near the trail.",
            "A family of {} was grazing nearby.",
            "This {} was resting under a tree.",
            "Incredible encounter with a {} today!",
            "Observed {} behavior patterns in the afternoon.",
            "Documentation of {} feeding habits.",
            "Rare sighting of a {} in this region.",
            "A group of {} was migrating through the area.",
        ]

        observation_ids = []
        for i in range(55):
            oid = generate_id()
            observation_ids.append(oid)
            uid = random.choice(user_ids)
            sid = random.choice(species_ids) if random.random() > 0.1 else None
            loc = random.choice(obs_locations)
            sp = db.query(Species).filter(Species.id == sid).first() if sid else None
            cn = sp.common_name.lower() if sp else "animal"
            template = random.choice(note_templates)
            note_text = template.format(cn)
            created = datetime.utcnow() - timedelta(days=random.randint(0, 180))

            db.add(Observation(
                id=oid, user_id=uid, species_id=sid,
                image_url=f"https://picsum.photos/seed/{oid[:8]}/800/600",
                latitude=loc[0] + random.uniform(-0.05, 0.05),
                longitude=loc[1] + random.uniform(-0.05, 0.05),
                address=loc[2], notes=note_text,
                confidence_score=round(random.uniform(0.65, 0.99), 1),
                ai_identified=random.random() > 0.3,
                identified_species_name=sp.common_name if sp else None,
                weather=random.choice(weathers),
                temperature=round(random.uniform(5, 38), 1),
                likes_count=random.randint(0, 45),
                comments_count=random.randint(0, 12),
                created_at=created,
            ))

        # ── Relationships ──
        rel_data = [
            ("predation", "The wolf is a major predator of the moose.", 0, 8),
            ("predation", "Lions prey on elephants, especially young or weak individuals.", 9, 4),
            ("predation", "Eagles hunt squirrels and small mammals.", 13, 15),
            ("competition", "Foxes and wolves compete for similar prey in overlapping territories.", 0, 8),
            ("mutualism", "Honey bees pollinate flowering plants while collecting nectar.", 7, 11),
            ("parasitism", "Ticks and parasites commonly affect large mammals like moose.", 8, 18),
            ("symbiosis", "Remoras attach to sharks for transportation and food scraps.", 3, 1),
            ("commensalism", "Cattle egrets follow grazing mammals to catch disturbed insects.", 4, 12),
            ("predation", "Peregrine falcons are apex avian predators.", 5, 2),
            ("mutualism", "Cleaner fish remove parasites from larger marine animals.", 6, 1),
            ("predation", "Lions are apex predators in the African savanna.", 9, 4),
            ("competition", "Hyenas and lions compete for carcasses.", 9, 14),
            ("mutualism", "Oxpeckers remove ticks from large African mammals.", 4, 12),
            ("predation", "Harpy eagles are apex predators of the rainforest canopy.", 19, 10),
            ("commensalism", "Mangrove roots provide nursery habitat for juvenile fish.", 6, 17),
        ]
        for rtype, desc, a_idx, b_idx in rel_data:
            if a_idx < len(species_ids) and b_idx < len(species_ids):
                db.add(Relationship(
                    id=generate_id(),
                    species_a_id=species_ids[a_idx],
                    species_b_id=species_ids[b_idx],
                    relationship_type=rtype, description=desc,
                ))

        # ── Achievements ──
        achieve_data = [
            ("First Steps", "Make your first observation", "observation", "observations", 1, 10),
            ("Explorer", "Make 10 observations", "observation", "observations", 10, 50),
            ("Master Observer", "Make 50 observations", "observation", "observations", 50, 200),
            ("Century Club", "Make 100 observations", "observation", "observations", 100, 500),
            ("Sharp Eye", "Identify 5 species correctly", "identification", "identifications", 5, 75),
            ("Taxonomist", "Identify 25 species correctly", "identification", "identifications", 25, 250),
            ("Community Star", "Get 100 likes on your observations", "community", "likes_received", 100, 150),
            ("Social Butterfly", "Make 20 community posts", "community", "posts", 20, 100),
            ("Globe Trotter", "Make observations in 5 different countries", "exploration", "countries_visited", 5, 300),
            ("Biome Master", "Observe species in 3 different biomes", "exploration", "biomes_visited", 3, 200),
            ("Conservation Hero", "Complete 3 conservation missions", "conservation", "missions_completed", 3, 400),
            ("Ecosystem Guardian", "Report 5 endangered species sightings", "conservation", "endangered_reports", 5, 350),
            ("Night Owl", "Make 10 nocturnal observations", "observation", "night_observations", 10, 80),
            ("Dawn Patrol", "Make 10 early morning observations", "observation", "morning_observations", 10, 80),
            ("Top Contributor", "Reach level 10", "community", "level", 10, 1000),
        ]
        achievement_ids = []
        for name, desc, cat, rtype, rcnt, xp in achieve_data:
            aid = generate_id()
            achievement_ids.append(aid)
            db.add(Achievement(
                id=aid, name=name, description=desc, category=cat,
                xp_reward=xp, requirement_count=rcnt, requirement_type=rtype,
                icon_url=f"https://api.dicebear.com/7.x/icons/svg?seed={name.replace(' ', '_')}",
            ))

        # ── User Achievements ──
        for uid in user_ids[:5]:
            earned_count = random.randint(1, 4)
            for aid in random.sample(achievement_ids, min(earned_count, len(achievement_ids))):
                db.add(UserAchievement(
                    id=generate_id(), user_id=uid, achievement_id=aid,
                    progress=random.randint(1, 10),
                    earned_at=datetime.utcnow() - timedelta(days=random.randint(1, 60)),
                ))

        # ── Missions ──
        mission_data = [
            ("Spring Birdwatching Challenge", "Observe and photograph 10 different bird species during spring migration.",
             "observation", 10, 200, "Birdwatching"),
            ("Urban Wildlife Survey", "Document wildlife species found in urban environments worldwide.",
             "observation", 15, 300, "Urban Wildlife"),
            ("Endangered Species Awareness", "Identify and report sightings of endangered species in your region.",
             "conservation", 5, 250, "Conservation"),
            ("Pollinator Watch", "Monitor and document pollinator activity in local gardens and parks.",
             "identification", 8, 150, "Pollinators"),
            ("Marine Life Discovery", "Explore coastal areas and document marine biodiversity.",
             "observation", 12, 350, "Marine"),
            ("Forest Ecology Education", "Learn about forest ecosystems by identifying 20 forest species.",
             "education", 20, 400, "Forests"),
        ]
        mission_ids = []
        for title, desc, mtype, target, xp, _ in mission_data:
            mid = generate_id()
            mission_ids.append(mid)
            db.add(Mission(
                id=mid, title=title, description=desc, mission_type=mtype,
                target_count=target, xp_reward=xp,
                image_url=f"https://picsum.photos/seed/{mid[:8]}/600/400",
                start_date=datetime.utcnow() - timedelta(days=30),
                end_date=datetime.utcnow() + timedelta(days=60),
                is_active=True,
            ))

        for uid in user_ids[:4]:
            for mid in random.sample(mission_ids, random.randint(1, 3)):
                prog = random.randint(0, 10)
                db.add(UserMission(
                    id=generate_id(), user_id=uid, mission_id=mid,
                    progress=prog, completed=prog >= 10,
                    completed_at=datetime.utcnow() if prog >= 10 else None,
                ))

        # ── Posts ──
        post_contents = [
            "Just spotted a magnificent Red Fox near my garden! The autumn colors made it extra special.",
            "Our group conducted a marine survey today and found incredible biodiversity along the reef.",
            "The monarch butterfly migration is one of nature's most spectacular events. Honored to witness it!",
            "Spent the morning photographing bird species in the wetlands. Over 30 species identified!",
            "New research suggests coral reef restoration is working. Great news for marine life!",
            "The mountain gorilla population is slowly recovering. Conservation efforts paying off!",
            "Amazing night walk in the rainforest - found 3 species of poison dart frogs!",
            "Golden eagles nesting season has begun. Spotted a pair near the cliff face today.",
            "Teaching kids about local wildlife today. Their enthusiasm for nature is inspiring!",
            "Documenting the decline of honeybee populations in urban areas. More green spaces needed!",
            "The underwater world never ceases to amaze. Spotted 5 new species on this dive!",
            "Early morning birdwatching rewards are unmatched. The dawn chorus is pure magic.",
        ]
        for i, content in enumerate(post_contents):
            uid = random.choice(user_ids)
            oid = random.choice(observation_ids) if random.random() > 0.3 else None
            db.add(Post(
                id=generate_id(), user_id=uid, observation_id=oid,
                content=content,
                image_urls=[f"https://picsum.photos/seed/post{i}/600/400"] if random.random() > 0.4 else None,
                likes_count=random.randint(2, 50),
                comments_count=random.randint(0, 8),
                created_at=datetime.utcnow() - timedelta(days=random.randint(0, 90)),
            ))

        # ── Knowledge Graph ──
        taxon_nodes = [
            ("Mammalia", "taxon", {"rank": "class", "phylum": "Chordata"}),
            ("Aves", "taxon", {"rank": "class", "phylum": "Chordata"}),
            ("Insecta", "taxon", {"rank": "class", "phylum": "Arthropoda"}),
            ("Reptilia", "taxon", {"rank": "class", "phylum": "Chordata"}),
            ("Amphibia", "taxon", {"rank": "class", "phylum": "Chordata"}),
        ]
        habitat_nodes = [
            ("Tropical Rainforest", "habitat", {"biome": "forest", "temperature": "warm"}),
            ("Open Ocean", "habitat", {"biome": "marine", "depth": "variable"}),
            ("Savanna", "habitat", {"biome": "grassland", "rainfall": "seasonal"}),
            ("Alpine Tundra", "habitat", {"biome": "tundra", "elevation": "high"}),
            ("Freshwater Wetlands", "habitat", {"biome": "wetland", "water": "fresh"}),
        ]
        ecosystem_nodes = [
            ("Coral Reef Ecosystem", "ecosystem", {"biodiversity": "high", "threats": "climate_change"}),
            ("Amazon Rainforest", "ecosystem", {"biodiversity": "highest", "area": "5.5M_km2"}),
        ]

        all_node_ids = []
        for label, ntype, props in taxon_nodes + habitat_nodes + ecosystem_nodes:
            nid = generate_id()
            all_node_ids.append((nid, label, ntype))
            db.add(KnowledgeGraphNode(
                id=nid, node_type=ntype, label=label, properties=props,
            ))

        for sid in species_ids[:12]:
            nid = generate_id()
            sp = db.query(Species).filter(Species.id == sid).first()
            all_node_ids.append((nid, sp.common_name, "species"))
            db.add(KnowledgeGraphNode(
                id=nid, species_id=sid, node_type="species",
                label=sp.common_name,
                properties={"scientific_name": sp.scientific_name, "conservation_status": sp.conservation_status},
            ))

        edge_types = ["taxonomy", "food_web", "habitat", "evolution"]
        for _ in range(25):
            if len(all_node_ids) >= 2:
                src, tgt = random.sample(all_node_ids, 2)
                db.add(KnowledgeGraphEdge(
                    id=generate_id(), source_id=src[0], target_id=tgt[0],
                    edge_type=random.choice(edge_types),
                    weight=round(random.uniform(0.1, 1.0), 2),
                ))

        db.commit()
        print("Database seeded successfully with comprehensive data!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
