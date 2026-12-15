"""Etiquetas (tags) de AniList en español. Las que no estén aquí se quedan en inglés.

ETIQUETAS: nombre oficial en inglés → español. ES_A_EN: al revés, para los enlaces al buscador de AniList.
"""

ETIQUETAS = {
    # --- demografía ---
    "Shounen": "Shōnen", "Shoujo": "Shōjo", "Seinen": "Seinen", "Josei": "Josei", "Kids": "Infantil",
    # --- protagonistas y reparto ---
    "Male Protagonist": "Protagonista masculino", "Female Protagonist": "Protagonista femenina",
    "Ensemble Cast": "Reparto coral", "Primarily Adult Cast": "Reparto sobre todo adulto",
    "Primarily Child Cast": "Reparto sobre todo infantil", "Primarily Teen Cast": "Reparto sobre todo adolescente",
    "Primarily Female Cast": "Reparto sobre todo femenino", "Primarily Male Cast": "Reparto sobre todo masculino",
    "Primarily Animal Cast": "Reparto sobre todo animal", "Anti-Hero": "Antihéroe", "Villainess": "Villana",
    "Heterosexual": "Heterosexual", "Twins": "Gemelos", "Siblings": "Hermanos", "Orphan": "Huérfano",
    "Tomboy": "Marimacho", "Tsundere": "Tsundere", "Kuudere": "Kuudere", "Dandere": "Dandere", "Yandere": "Yandere",
    "Delinquents": "Delincuentes", "Gyaru": "Gyaru", "Otaku Culture": "Cultura otaku", "Twins & Siblings": "Gemelos y hermanos",
    "Bisexual": "Bisexual", "Transgender": "Transgénero", "Non-fictional": "No ficción", "Age Gap": "Diferencia de edad",
    "Office Lady": "Oficinista", "Elderly Protagonist": "Protagonista anciano", "Kemonomimi": "Kemonomimi",
    "Androids": "Androides", "Cyborg": "Cíborg", "Robots": "Robots", "Aliens": "Extraterrestres",
    "Angels": "Ángeles", "Demons": "Demonios", "Dragons": "Dragones", "Elf": "Elfos", "Fairy": "Hadas",
    "Ghost": "Fantasmas", "Gods": "Dioses", "Vampire": "Vampiros", "Werewolf": "Hombres lobo", "Zombie": "Zombis",
    "Yokai": "Yōkai", "Kaiju": "Kaiju", "Mermaid": "Sirenas", "Oni": "Oni", "Witch": "Brujas", "Ninja": "Ninjas",
    "Samurai": "Samuráis", "Pirates": "Piratas", "Cowboys": "Vaqueros", "Maids": "Criadas", "Butler": "Mayordomo",
    "Idol": "Ídolos", "Musician": "Músicos", "Chefs": "Cocineros", "Teacher": "Profesor", "Doctor": "Médico",
    "Police": "Policía", "Detective": "Detective", "Assassins": "Asesinos", "Mercenary": "Mercenarios",
    "Spearplay": "Lanzas", "Swordplay": "Espadas", "Archery": "Tiro con arco", "Martial Arts": "Artes marciales",
    "Battle Royale": "Battle royale", "Dissociative Identities": "Identidades disociadas", "Amnesia": "Amnesia",
    "Animals": "Animales", "Cats": "Gatos", "Dogs": "Perros", "Shapeshifting": "Cambiaformas",
    "Body Swapping": "Intercambio de cuerpos", "Cosplay": "Cosplay", "Crossdressing": "Travestismo",
    "Gender Bending": "Cambio de género", "Heterochromia": "Heterocromía", "Masculine Female": "Mujer masculina",
    "Feminine Male": "Hombre femenino", "Super Power": "Superpoderes", "Superhero": "Superhéroes",
    "Magic": "Magia", "Necromancy": "Nigromancia", "Alchemy": "Alquimia", "Curses": "Maldiciones", "Exorcism": "Exorcismo",
    "Body Horror": "Horror corporal", "Gore": "Gore", "Cannibalism": "Canibalismo", "Torture": "Tortura",
    "Suicide": "Suicidio", "Death Game": "Juego mortal", "Survival": "Supervivencia", "Revenge": "Venganza",
    "Tragedy": "Tragedia", "Philosophy": "Filosofía", "Coming of Age": "Madurez", "Found Family": "Familia elegida",
    "Family Life": "Vida familiar", "Parenthood": "Paternidad", "Pregnancy": "Embarazo", "Marriage": "Matrimonio",
    "Love Triangle": "Triángulo amoroso", "Harem": "Harén", "Reverse Harem": "Harén inverso", "Boys' Love": "Boys' love",
    "Yuri": "Yuri", "Shounen Ai": "Shōnen-ai", "Shoujo Ai": "Shōjo-ai", "Teens' Love": "Amor adolescente",
    "Unrequited Love": "Amor no correspondido", "Rehabilitation": "Rehabilitación", "Disability": "Discapacidad",
    "Mental Illness": "Enfermedad mental", "Bullying": "Acoso escolar", "Drugs": "Drogas", "Alcohol": "Alcohol",
    "Gambling": "Apuestas", "Crime": "Crimen", "Terrorism": "Terrorismo", "Politics": "Política", "Military": "Militar",
    "War": "Guerra", "Espionage": "Espionaje", "Conspiracy": "Conspiración", "Cult": "Secta", "Religion": "Religión",
    "Mythology": "Mitología", "Folklore": "Folclore", "Historical": "Histórico", "Alternate Universe": "Universo alternativo",
    "Isekai": "Isekai", "Reincarnation": "Reencarnación", "Time Manipulation": "Manipulación del tiempo",
    "Time Skip": "Salto temporal", "Time Loop": "Bucle temporal", "Primarily Adult": "Sobre todo adultos",
    "Post-Apocalyptic": "Postapocalíptico", "Dystopian": "Distopía", "Utopia": "Utopía", "Cyberpunk": "Cyberpunk",
    "Steampunk": "Steampunk", "Space": "Espacio", "Space Opera": "Ópera espacial", "Mecha": "Mecha", "Real Robot": "Robots realistas",
    "Super Robot": "Superrobots", "Artificial Intelligence": "Inteligencia artificial", "Virtual World": "Mundo virtual",
    "Video Games": "Videojuegos", "Full CGI": "Todo en CGI", "Augmented Reality": "Realidad aumentada",
    "Urban Fantasy": "Fantasía urbana", "High Fantasy": "Alta fantasía", "Dark Fantasy": "Fantasía oscura",
    "Sword & Sorcery": "Espada y brujería", "Fairy Tale": "Cuento de hadas", "Super Robots": "Superrobots",
    "Travel": "Viajes", "Urban": "Urbano", "Rural": "Rural", "Island": "Isla", "Desert": "Desierto",
    "Outdoor Activities": "Actividades al aire libre", "Camping": "Acampada", "Food": "Comida", "Cooking": "Cocina",
    "Agriculture": "Agricultura", "Fishing": "Pesca", "Workplace": "Trabajo", "Office": "Oficina", "Work": "Trabajo",
    "School": "Instituto", "School Club": "Club escolar", "College": "Universidad", "Boarding School": "Internado",
    "Kindergarten": "Guardería", "Classic Literature": "Literatura clásica", "Writing": "Escritura", "Manga": "Manga",
    "Anime": "Anime", "Art": "Arte", "Photography": "Fotografía", "Fashion": "Moda", "Music": "Música",
    "Band": "Grupo musical", "Dancing": "Baile", "Theater": "Teatro", "Acting": "Interpretación", "Rakugo": "Rakugo",
    "Calligraphy": "Caligrafía", "Shogi": "Shōgi", "Go": "Go", "Chess": "Ajedrez", "Mahjong": "Mahjong",
    "Card Battle": "Duelos de cartas", "Board Game": "Juegos de mesa", "Games": "Juegos", "E-Sports": "Deportes electrónicos",
    "Puzzle": "Rompecabezas", "Tanks": "Tanques", "Aviation": "Aviación", "Ships": "Barcos", "Trains": "Trenes",
    "Motorcycles": "Motos", "Cars": "Coches", "Racing": "Carreras", "Cycling": "Ciclismo", "Baseball": "Béisbol",
    "Basketball": "Baloncesto", "Football": "Fútbol americano", "Soccer": "Fútbol", "Volleyball": "Voleibol",
    "Tennis": "Tenis", "Table Tennis": "Tenis de mesa", "Badminton": "Bádminton", "Boxing": "Boxeo",
    "Wrestling": "Lucha libre", "Judo": "Judo", "Karate": "Kárate", "Kendo": "Kendo", "Sumo": "Sumo",
    "Swimming": "Natación", "Golf": "Golf", "Ice Skating": "Patinaje sobre hielo", "Skiing": "Esquí",
    "Skateboarding": "Monopatín", "Surfing": "Surf", "Climbing": "Escalada", "Rugby": "Rugby", "Hockey": "Hockey",
    "Lacrosse": "Lacrosse", "Fencing": "Esgrima", "Athletics": "Atletismo", "Wuxia": "Wuxia", "Cultivation": "Cultivo",
    "Gourmet": "Gourmet", "Iyashikei": "Iyashikei", "Slapstick": "Humor físico", "Parody": "Parodia",
    "Satire": "Sátira", "Surreal Comedy": "Comedia surrealista", "Meta": "Metaficción", "Episodic": "Episódico",
    "Anthology": "Antología", "Nonlinear Storytelling": "Narración no lineal", "Unreliable Narrator": "Narrador poco fiable",
    "Tragicomedy": "Tragicomedia", "Psychological": "Psicológico", "Thriller": "Suspense", "Mystery": "Misterio",
    "Noir": "Cine negro", "Police Procedural": "Procedimental policial", "Rotoscoping": "Rotoscopia",
    "Stop Motion": "Stop motion", "Puppetry": "Marionetas", "Flash": "Flash", "4-koma": "4-koma", "Webtoon": "Webtoon",
    "Long Strip": "Tira larga", "Full Color": "A todo color", "Achromatic": "Acromático", "Advertisement": "Anuncio",
    "Educational": "Educativo", "Documentary": "Documental", "Promotional": "Promocional", "Remake": "Remake",
    "Adoption": "Adopción", "Medicine": "Medicina", "Economics": "Economía", "Science": "Ciencia", "Environmental": "Medio ambiente",
    "Ecchi": "Ecchi", "Nudity": "Desnudos", "Lost Civilization": "Civilización perdida", "Monster Girl": "Chicas monstruo",
    "Monster Boy": "Chicos monstruo", "Kuuki-Yomi": "Leer el ambiente", "Language Barrier": "Barrera del idioma",
    "Foreign": "Extranjero", "Historical Figures": "Personajes históricos", "Inn": "Posada", "Hikikomori": "Hikikomori",
    "Proxy Battle": "Batallas por delegación", "Tournament": "Torneo", "Lost Love": "Amor perdido", "Memory Manipulation": "Manipulación de la memoria",
    "Body Image": "Imagen corporal", "Ojou-sama": "Señorita de buena familia", "Afterlife": "Más allá", "Hell": "Infierno",
    "Heaven": "Cielo", "Apocalypse": "Apocalipsis", "Rescue": "Rescate", "Kingdom Management": "Gestión de un reino",
    "Economy": "Economía", "Natural Disaster": "Desastre natural", "Augmented Body": "Cuerpo aumentado",
    "Assassination": "Asesinato", "Battle": "Batalla", "Episode Cliffhanger": "Final en suspense",
    "Lost Memory": "Memoria perdida", "Outer Space": "Espacio exterior", "Sci-Fi": "Ciencia ficción",
    "Drawing": "Dibujo", "Language": "Idioma", "Mafia": "Mafia", "Yakuza": "Yakuza", "Gangs": "Pandillas",
    "Prison": "Cárcel", "Slavery": "Esclavitud", "Royal Affairs": "Asuntos de la realeza", "Nobility": "Nobleza",
    "Succubus": "Súcubo", "Tokusatsu": "Tokusatsu", "Henshin": "Transformación", "Mahou Shoujo": "Chicas mágicas",
    "Magic Academy": "Academia de magia", "Trains & Railways": "Trenes", "Summer": "Verano", "Winter": "Invierno",
    "Christmas": "Navidad", "Halloween": "Halloween", "Wilderness": "Naturaleza salvaje", "Ocean": "Océano",
    "Pets": "Mascotas", "Horticulture": "Horticultura", "Bar": "Bar", "Cafe": "Cafetería", "Restaurant": "Restaurante",
    "Hospital": "Hospital", "Military Academy": "Academia militar", "Post-Apocalypse": "Postapocalipsis",
    "Real Life": "Vida real", "Slow Life": "Vida tranquila", "Rural Life": "Vida rural", "Urban Life": "Vida urbana",
    "Classroom": "Aula", "Student Council": "Consejo estudiantil", "Teens": "Adolescentes", "Childhood Friends": "Amigos de la infancia",
    "Fake Relationship": "Relación falsa", "Arranged Marriage": "Matrimonio concertado", "Polyamorous": "Poliamor",
    "Flirtation": "Coqueteo", "Love Comedy": "Comedia romántica", "Office Romance": "Romance en la oficina",
    "Shounen-ai": "Shōnen-ai", "Henshin Hero": "Héroe transformable", "Spirits": "Espíritus", "Youkai": "Yōkai",
    "Lost World": "Mundo perdido", "Monster": "Monstruos", "Giant Monsters": "Monstruos gigantes", "Giant Robots": "Robots gigantes",
    "Large Breasts": "Pechos grandes", "Fugitive": "Fugitivo", "Hiding": "Esconderse", "Chuunibyou": "Chūnibyō",
    "Male Harem": "Harén masculino", "Female Harem": "Harén femenino", "Primarily Teen": "Sobre todo adolescentes",
}

ES_A_EN = {}
for _k, _v in ETIQUETAS.items():
    ES_A_EN.setdefault(_v, _k)  # si dos dan lo mismo, vale la primera


def es(nombre):
    """La etiqueta en español (o tal cual si no está en la tabla)."""
    return ETIQUETAS.get(nombre, nombre)


def en(nombre):
    """El nombre oficial en inglés de una etiqueta ya traducida (para el buscador de AniList)."""
    return ES_A_EN.get(nombre, nombre)
