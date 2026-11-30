# Naproti-content

Grafika, obsazení světů a balíčky pro appku [Naproti](https://github.com/lioilsources/Naproti)
(NAPROTI_PLAN R8, kap. 11). Vede ho session @L40S; kódovací session sem posílá jen objednávku jako PR.

## Rozhraní s appkou

- Objednávka: [`docs/art-requests.md`](docs/art-requests.md) – co, v jakém pořadí, stav.
- Formát dodávky: [`specs/art-delivery.md`](https://github.com/lioilsources/Naproti/blob/main/specs/art-delivery.md) v repu Naproti.
- Formát balíčku: [`specs/pack.md`](https://github.com/lioilsources/Naproti/blob/main/specs/pack.md) v repu Naproti.
- Vydané balíčky: GitHub Releases tohoto repa (`pack-<world>-<ver>-<1x|2x>`), sha256 jde PR do `Naproti/packs.lock`.

## Struktura

- `content/style.yaml` – společné zadání obrazu (11.1).
- `content/worlds/<world>/cast.yaml` – obsazení světa: id, tým, role, třída figurky a obrázku, popis, paleta, hlas.
- `review/` – varianty k výběru (style check, kontaktní listy, `picks.yaml`).
- `delivery/<world>/` – dodávka pro `naproti art qa` a `art pack`; velká data nejdou do gitu.
- Workflow a seedy se ukládají sem, aby šlo ve výrobě pokračovat i jinde (rizika, kap. 17).

## Pravidla

Repo je veřejné: žádné LAN adresy, domovské cesty, názvy svazků, e-maily ani klíče. Licence každého modelu
a výstupu do `SOURCES.yaml` (11.7). Žádná postava ani styl nesmí připomínat existující film nebo studio (R13).
