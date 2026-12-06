"""Picks per world: figure seed (front view v1) and flat portrait seed per character; props/textures/music seeds.
Chosen from review sheets (tools/worlds/sheet.py); Olin delegated the picks on 2026-12-05."""
PICKS = {
    # farma: only the game props added later (tools/worlds/add_props2.py); the rest is tools/farma
    "farma": {"props": {"dart": 2, "button": 2, "domino": 2, "pool_cue": 2}, "rot": {"dart": 40}},
    "dzungle": {
        "fig": {"opicka": 1, "papousek": 3, "gorila": 1, "orangutan": 1, "ara": 3, "kakadu": 3, "tygrik": 1,
                "ocelot": 3, "tygr": 1, "panter": 2, "tygrice": 1, "tygr_sef": 3, "zabka": 1, "lenochod": 1},
        "flat": {"opicka": 1, "papousek": 1, "gorila": 1, "orangutan": 1, "ara": 1, "kakadu": 1, "tygrik": 2,
                 "ocelot": 1, "tygr": 1, "panter": 2, "tygrice": 1, "tygr_sef": 1, "zabka": 1, "lenochod": 1},
        # darts came out tip down: rot turns them (degrees counter-clockwise) so the tip points up
        "props": {"dart": 2, "domino": 4, "pool_cue": 2}, "rot": {"dart": 210},
        "tex": {"table": 2},
    },
    "ocean": {
        "fig": {"rybka": 1, "delfinek": 2, "zelva": 3, "tulen": 1, "konik": 3, "velryba": 3, "krabik": 1,
                "krevetka": 1, "humr": 1, "chobotnice": 1, "rak": 3, "krab_sef": 1, "uhor": 2, "hvezdice": 1},
        "flat": {"rybka": 2, "delfinek": 1, "zelva": 1, "tulen": 1, "konik": 1, "velryba": 1, "krabik": 2,
                 "krevetka": 2, "humr": 1, "chobotnice": 1, "rak": 2, "krab_sef": 2, "uhor": 2, "hvezdice": 1},
        "props": {"dart": 2, "domino": 2, "pool_cue": 2, "food": 2}, "rot": {"dart": 210},
    },
    "vesmir": {
        "fig": {"kotatko": 3, "zajic_raketa": 4, "medved_kosmo": 1, "sova_kosmo": 3, "liska_kosmo": 1, "pes_kapitan": 1,
                "ufoncik": 2, "ufon_skok": 2, "ufon_velky": 3, "robotek": 2, "ufonka": 2, "ufon_sef": 3, "mimozem": 2,
                "slimak_vesmir": 3},
        "flat": {"kotatko": 2, "zajic_raketa": 2, "medved_kosmo": 1, "sova_kosmo": 1, "liska_kosmo": 1, "pes_kapitan": 2,
                 "ufoncik": 2, "ufon_skok": 3, "ufon_velky": 1, "robotek": 2, "ufonka": 2, "ufon_sef": 3, "mimozem": 3,
                 "slimak_vesmir": 1},
        # pool_cue s2 had two cues; s1 is diagonal, rotated flat with the tip to the right
        "props": {"button": 2, "domino": 4}, "rot": {"dart": 40, "pool_cue": -43},
        "puzzle": 2,
    },
    "dino": {
        "fig": {"dino_mimino": 1, "parasaur": 1, "triceratops": 2, "stegosaur": 1, "brontosaurka": 3, "brachio": 1,
                "raptorek": 1, "kompso": 1, "ankylo": 1, "pterodaktyl": 1, "raptorka": 2, "rex_sef": 1, "vejce": 2,
                "zelva_dino": 2},
        # raptorka flats s1/s3 read as a girl in a feather headdress: s2 is the bird-like dino
        "flat": {"dino_mimino": 1, "parasaur": 1, "triceratops": 2, "stegosaur": 2, "brontosaurka": 2, "brachio": 2,
                 "raptorek": 1, "kompso": 1, "ankylo": 3, "pterodaktyl": 1, "raptorka": 2, "rex_sef": 1, "vejce": 1,
                 "zelva_dino": 2},
        "props": {"button": 2, "domino": 4, "pool_cue": 2}, "rot": {"dart": 210},
    },
    "hrad": {
        "fig": {"mysak": 1, "mys_posel": 1, "mys_rytir": 2, "mys_mudrc": 1, "mys_kralovna": 2, "mys_kral": 1, "dracek": 1,
                "jesterka": 1, "drak_velky": 1, "drak_moudry": 1, "drakyne": 1, "drak_sef": 3, "strasidylko": 2,
                "slimak_hrad": 2},
        "flat": {"mysak": 1, "mys_posel": 2, "mys_rytir": 3, "mys_mudrc": 2, "mys_kralovna": 2, "mys_kral": 2, "dracek": 1,
                 "jesterka": 3, "drak_velky": 1, "drak_moudry": 3, "drakyne": 1, "drak_sef": 2, "strasidylko": 2,
                 "slimak_hrad": 2},
        "props": {"button": 2, "pool_cue": 2, "food": 2}, "rot": {"dart": 210},
    },
    "cukrarna": {
        # makronka, bonbon, zele, lizatko: seeds 1-4 came out as plain dolls; s5-8 from the "living candy" prompts
        "fig": {"muffin": 3, "makronka": 6, "dort": 2, "babovka": 4, "dortice": 2, "dort_kral": 1, "bonbon": 7, "zele": 7,
                "lizatko": 8, "cokolada": 1, "pendrek": 3, "bonbon_sef": 1, "gumovy_medved": 1, "slimak_cukr": 2},
        "flat": {"muffin": 1, "makronka": 1, "dort": 2, "babovka": 3, "dortice": 1, "dort_kral": 1, "bonbon": 1, "zele": 1,
                 "lizatko": 1, "cokolada": 1, "pendrek": 2, "bonbon_sef": 2, "gumovy_medved": 1, "slimak_cukr": 2},
        "props": {"pool_cue": 2}, "rot": {"dart": 40},
    },
    "led": {
        "fig": {"tucnacek": 1, "tucnak_klouz": 1, "mroz": 1, "tucnak_moudry": 1, "tucnacice": 2, "tucnak_kral": 1,
                "medvidek": 1, "polarni_liska": 2, "medved_velky": 1, "sob": 2, "medvedice": 2, "medved_sef": 1, "lumik": 2,
                "tulenik": 3},
        "flat": {"tucnacek": 1, "tucnak_klouz": 2, "mroz": 2, "tucnak_moudry": 2, "tucnacice": 2, "tucnak_kral": 2,
                 "medvidek": 2, "polarni_liska": 2, "medved_velky": 2, "sob": 1, "medvedice": 2, "medved_sef": 2, "lumik": 2,
                 "tulenik": 2},
        "props": {"button": 2, "domino": 2, "pool_cue": 2}, "rot": {"dart": 40},
    },
    "zahrada": {
        "fig": {"beruska": 1, "vcelka": 2, "cmelak": 1, "motyl": 2, "vcela_kralovna": 3, "slunecko": 1, "mravenecek": 2,
                "cvrcek": 2, "chroust": 2, "mravenec_moudry": 1, "rohac": 2, "mravenec_sef": 1, "zizala": 1,
                "snek_zahrada": 2},
        "flat": {"beruska": 2, "vcelka": 2, "cmelak": 2, "motyl": 1, "vcela_kralovna": 3, "slunecko": 1, "mravenecek": 2,
                 "cvrcek": 2, "chroust": 2, "mravenec_moudry": 1, "rohac": 1, "mravenec_sef": 2, "zizala": 2,
                 "snek_zahrada": 1},
        "props": {"button": 2, "pool_cue": 2}, "rot": {"dart": 40},
    },
    "hrackarna": {
        "fig": {"plysacek": 1, "plys_zajic": 1, "plys_slon": 1, "plys_sova": 1, "hadrova_panenka": 1, "plys_medved": 2,
                "navijeci_mys": 3, "zabka_klic": 2, "tin_robot": 2, "tin_ptacek": 3, "balerina": 1, "vojacek_sef": 1,
                "cert_krabicka": 1, "auticko": 4},
        "flat": {"plysacek": 1, "plys_zajic": 2, "plys_slon": 2, "plys_sova": 1, "hadrova_panenka": 2, "plys_medved": 2,
                 "navijeci_mys": 2, "zabka_klic": 2, "tin_robot": 2, "tin_ptacek": 1, "balerina": 1, "vojacek_sef": 1,
                 "cert_krabicka": 2, "auticko": 2},
        "props": {"pool_cue": 2}, "rot": {"dart": 210}, "puzzle": 2,
    },
}
