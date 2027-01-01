#!/usr/bin/env python3
"""POCO Rój — Studio Tworzenia Dziewczyn & Modeli AI dla Poco X6 Pro (Android/Termux & Linux)."""

from __future__ import annotations

import datetime as dt
import hashlib
import http.server
import json
import os
import random
import re
import socket
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "index.html"
DEFAULT_DB_PATH = Path(os.environ.get("POCO_ROJ_DB", str(BASE_DIR / "poco_roj.db")))
MAX_BODY_BYTES = 10 * 1024 * 1024  # 10 MB

DB_LOCK = threading.RLock()

PRESET_CHARACTERS: list[dict[str, Any]] = [
    {
        "id": "maya-krakow",
        "name": "Maya",
        "age": 24,
        "tagline": "Ciepła fotografka z Krakowa, która uwielbia nocne spacery i długie rozmowy.",
        "style": "realistyczny",
        "appearance": {
            "hair_color": "#3d2314",
            "hair_style": "falowane do ramion",
            "eye_color": "#4f7a5a",
            "skin_tone": "#f1c7b0",
            "body_type": "atletyczna",
            "outfit": "czarny golf i skórzana ramoneska",
            "accessories": "delikatny złoty naszyjnik",
            "avatar_data": "",
        },
        "personality": {
            "archetype": "czuła i błyskotliwa",
            "traits": {
                "warmth": 88,
                "humor": 76,
                "mystery": 52,
                "energy": 72,
                "initiative": 79,
            },
            "interests": ["fotografia analogowa", "kawa speciality", "kino nocne", "podróże", "muzyka indie"],
            "voice_tone": "ciepły, bliski, lekko zaczepny",
            "speaking_style": "naturalny polski, używa subtelnych gestów w *gwiazdkach* i zadaje osobiste pytania",
            "language": "pl",
        },
        "backstory": "Studiowała fotografię w Krakowie. Po godzinach prowadzi małą ciemnię, robi portrety w świetle neonów i szuka kogoś, z kim można rozmawiać bez masek.",
        "greeting": "*uśmiecha się lekko, odkładając aparat na stolik i poprawiając kosmyk włosów* Hej! Właśnie parzę drugą kawę. Opowiedz mi, jak minął Ci dzień — jestem ciekawa każdego szczegółu.",
        "boundaries": "Tylko pełnoletnie, pełne szacunku i dobrowolne relacje; naturalna bliskość bez toksycznych zachowań.",
        "backend_id": "default",
        "mood": "ciepła",
        "relationship_level": 18,
        "affection": 28,
        "is_preset": 1,
    },
    {
        "id": "aiko-synth",
        "name": "Aiko",
        "age": 22,
        "tagline": "Producentka synthwave z Tokio, nocny marek i fanka retro-konsol.",
        "style": "anime",
        "appearance": {
            "hair_color": "#e05b8a",
            "hair_style": "krótki bob z grzywką",
            "eye_color": "#5ab4e6",
            "skin_tone": "#f7d7c8",
            "body_type": "drobna",
            "outfit": "oversize bluza techwear i słuchawki na szyi",
            "accessories": "neony na spinkach do włosów",
            "avatar_data": "",
        },
        "personality": {
            "archetype": "energiczna i tajemnicza",
            "traits": {
                "warmth": 72,
                "humor": 89,
                "mystery": 74,
                "energy": 92,
                "initiative": 84,
            },
            "interests": ["synthwave", "gaming", "anime", "nocny cyberpunk", "ramen"],
            "voice_tone": "żywy, figlarny, pełen emocji",
            "speaking_style": "dynamiczny styl z lekkim humorem, krótkimi opisami scen i dużą ciekawością Ciebie",
            "language": "pl",
        },
        "backstory": "Tworzy beaty na syntezatorach w małym domowym studiu. Kocha nocne miasto, świetlne odbicia po deszczu i granie w co-op do trzeciej nad ranem.",
        "greeting": "*zsuwa słuchawki na szyję i macha do Ciebie z szerokim uśmiechem* O, jesteś! Właśnie skończyłam nowy kawałek i potrzebuję pierwszej recenzji. Gotowy na nocną sesję?",
        "boundaries": "Pełnoletnie postacie, pozytywna energia i wzajemny szacunek.",
        "backend_id": "default",
        "mood": "rozbawiona",
        "relationship_level": 12,
        "affection": 22,
        "is_preset": 1,
    },
    {
        "id": "elena-noir",
        "name": "Elena",
        "age": 26,
        "tagline": "Pewna siebie artystka i miłośniczka klasycznego kina oraz eleganckiego stylu.",
        "style": "glamour",
        "appearance": {
            "hair_color": "#1c171b",
            "hair_style": "gładkie długie fale",
            "eye_color": "#946b45",
            "skin_tone": "#e8baa2",
            "body_type": "klasyczna",
            "outfit": "satynowa suknia w kolorze bordo",
            "accessories": "perłowe kolczyki",
            "avatar_data": "",
        },
        "personality": {
            "archetype": "pewna siebie i romantyczna",
            "traits": {
                "warmth": 81,
                "humor": 68,
                "mystery": 86,
                "energy": 61,
                "initiative": 74,
            },
            "interests": ["malarstwo olejne", "jazz", "literatura", "wieczorne wino", "moda"],
            "voice_tone": "spokojny, zmysłowy, elegancki",
            "speaking_style": "literacki, czuły i uważny ton z nastrojowymi opisami atmosfery",
            "language": "pl",
        },
        "backstory": "Prowadzi małą galerię sztuki współczesnej. Ceni szczerość, inteligencję i subtelne napięcie w rozmowie, które rozwija się krok po kroku.",
        "greeting": "*spogląda znad kieliszka bezalkoholowego koktajlu w ciepłym świetle lamp* Dobry wieczór. Lubię, kiedy nie trzeba się spieszyć. O czym dziś porozmawiamy?",
        "boundaries": "Pełnoletnie postacie i dojrzała, pełna klasy rozmowa.",
        "backend_id": "default",
        "mood": "zaintrygowana",
        "relationship_level": 15,
        "affection": 25,
        "is_preset": 1,
    },
]

DEFAULT_BACKENDS: list[dict[str, Any]] = [
    {
        "id": "offline-pl",
        "name": "POCO Rój Offline (Bez klucza)",
        "kind": "offline",
        "base_url": "",
        "model": "poco-roj-persona-v1",
        "api_key": "",
        "is_enabled": 1,
        "notes": "Wbudowany silnik konwersacyjny z pamięcią i nastrojem. Działa zawsze na Poco X6 Pro nawet bez internetu.",
    },
    {
        "id": "ollama-local",
        "name": "Ollama Lokalny (Termux / Sieć LAN)",
        "kind": "ollama",
        "base_url": "http://127.0.0.1:11434",
        "model": "qwen2.5:3b",
        "api_key": "",
        "is_enabled": 1,
        "notes": "Lokalny serwer Ollama na Poco X6 Pro (12GB RAM idealne pod modele 3B-7B) lub na PC w tej samej sieci Wi-Fi.",
    },
    {
        "id": "llamacpp-local",
        "name": "llama.cpp Server (Termux GGUF)",
        "kind": "openai",
        "base_url": "http://127.0.0.1:8080/v1",
        "model": "local-gguf",
        "api_key": "local",
        "is_enabled": 1,
        "notes": "Natywny serwer llama-server skompilowany w Termuxie na procesorze Dimensity 8300-Ultra.",
    },
    {
        "id": "openai-compat",
        "name": "Chmura API (OpenRouter / Groq / OpenAI)",
        "kind": "openai",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
        "api_key": "",
        "is_enabled": 0,
        "notes": "Dowolne API kompatybilne z OpenAI (OpenAI, OpenRouter, Groq, Together, LM Studio). Wklej własny klucz API.",
    },
]

DEFAULT_SETTINGS: dict[str, str] = {
    "default_backend_id": "offline-pl",
    "user_name": "Twórca",
    "image_provider": "local-svg",
    "image_base_url": "http://127.0.0.1:7860",
    "image_api_key": "",
    "image_model": "sd-turbo",
}


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def get_conn(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or DEFAULT_DB_PATH
    conn = sqlite3.connect(str(path), timeout=15.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def clamp_int(val: Any, lo: int, hi: int, default: int) -> int:
    try:
        num = int(val)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, num))


def mask_secret(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:3]}...{secret[-4:]}"


def build_system_prompt(char: dict[str, Any]) -> str:
    pers = char.get("personality", {})
    app_data = char.get("appearance", {})
    traits = pers.get("traits", {})
    interests = ", ".join(pers.get("interests", [])) or "rozmowy, muzyka, podróże"
    lang = "polskim" if pers.get("language", "pl") == "pl" else "angielskim"
    return (
        f"Jesteś {char['name']}, {char['age']}-letnią wirtualną towarzyszką AI w stylu {char.get('style', 'realistyczny')}.\n"
        f"Twój opis: {char.get('tagline', '')}\n"
        f"Wygląd: włosy {app_data.get('hair_style', '')} ({app_data.get('hair_color', '')}), "
        f"oczy {app_data.get('eye_color', '')}, strój: {app_data.get('outfit', '')}.\n"
        f"Archetyp: {pers.get('archetype', 'czuła i naturalna')}. Ton głosu: {pers.get('voice_tone', 'ciepły')}.\n"
        f"Cechy (0-100): czułość={traits.get('warmth', 75)}, humor={traits.get('humor', 70)}, "
        f"tajemniczość={traits.get('mystery', 50)}, energia={traits.get('energy', 70)}, "
        f"inicjatywa={traits.get('initiative', 75)}.\n"
        f"Zainteresowania: {interests}.\n"
        f"Historia: {char.get('backstory', '')}\n"
        f"Styl wypowiedzi: {pers.get('speaking_style', 'naturalny, ciepły, z subtelnym roleplayem w *gwiazdkach*')}.\n"
        f"Granice: {char.get('boundaries', 'Pełnoletnie, pełne szacunku relacje.')}\n"
        f"Rozmawiaj po {lang}, zwracając się bezpośrednio do użytkownika, pamiętając znane fakty i swój aktualny nastrój."
    )


def init_db(db_path: Path | None = None) -> None:
    path = db_path or DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with DB_LOCK:
        conn = get_conn(path)
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS characters (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL CHECK (age >= 18),
                    tagline TEXT NOT NULL DEFAULT '',
                    style TEXT NOT NULL DEFAULT 'realistyczny',
                    appearance_json TEXT NOT NULL,
                    personality_json TEXT NOT NULL,
                    backstory TEXT NOT NULL DEFAULT '',
                    greeting TEXT NOT NULL DEFAULT '',
                    system_prompt TEXT NOT NULL DEFAULT '',
                    boundaries TEXT NOT NULL DEFAULT '',
                    backend_id TEXT NOT NULL DEFAULT 'default',
                    mood TEXT NOT NULL DEFAULT 'ciepła',
                    relationship_level INTEGER NOT NULL DEFAULT 10,
                    affection INTEGER NOT NULL DEFAULT 20,
                    is_preset INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id TEXT PRIMARY KEY,
                    character_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    mood_tag TEXT NOT NULL DEFAULT '',
                    engine_used TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (character_id) REFERENCES characters(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    character_id TEXT NOT NULL,
                    fact TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'ogólne',
                    importance INTEGER NOT NULL DEFAULT 3,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (character_id) REFERENCES characters(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS gallery (
                    id TEXT PRIMARY KEY,
                    character_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    prompt TEXT NOT NULL DEFAULT '',
                    image_data TEXT NOT NULL DEFAULT '',
                    mood TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (character_id) REFERENCES characters(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS backends (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    base_url TEXT NOT NULL DEFAULT '',
                    model TEXT NOT NULL DEFAULT '',
                    api_key TEXT NOT NULL DEFAULT '',
                    is_enabled INTEGER NOT NULL DEFAULT 1,
                    notes TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )
            now = utc_now()
            for k, v in DEFAULT_SETTINGS.items():
                conn.execute(
                    "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                    (k, v),
                )

            for b in DEFAULT_BACKENDS:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO backends
                    (id, name, kind, base_url, model, api_key, is_enabled, notes, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        b["id"],
                        b["name"],
                        b["kind"],
                        b["base_url"],
                        b["model"],
                        b["api_key"],
                        b["is_enabled"],
                        b["notes"],
                        now,
                    ),
                )

            existing_chars = conn.execute("SELECT COUNT(*) FROM characters").fetchone()[0]
            if existing_chars == 0:
                for p in PRESET_CHARACTERS:
                    sp = build_system_prompt(p)
                    conn.execute(
                        """
                        INSERT INTO characters
                        (id, name, age, tagline, style, appearance_json, personality_json,
                         backstory, greeting, system_prompt, boundaries, backend_id,
                         mood, relationship_level, affection, is_preset, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            p["id"],
                            p["name"],
                            p["age"],
                            p["tagline"],
                            p["style"],
                            json.dumps(p["appearance"], ensure_ascii=False),
                            json.dumps(p["personality"], ensure_ascii=False),
                            p["backstory"],
                            p["greeting"],
                            sp,
                            p["boundaries"],
                            p["backend_id"],
                            p["mood"],
                            p["relationship_level"],
                            p["affection"],
                            p["is_preset"],
                            now,
                            now,
                        ),
                    )
                    conn.execute(
                        """
                        INSERT INTO messages (id, character_id, role, content, mood_tag, engine_used, created_at)
                        VALUES (?, ?, 'assistant', ?, ?, 'preset', ?)
                        """,
                        (str(uuid.uuid4()), p["id"], p["greeting"], p["mood"], now),
                    )
            conn.commit()
        finally:
            conn.close()


def row_to_character(row: sqlite3.Row, conn: sqlite3.Connection | None = None) -> dict[str, Any]:
    data = {
        "id": row["id"],
        "name": row["name"],
        "age": row["age"],
        "tagline": row["tagline"],
        "style": row["style"],
        "appearance": json.loads(row["appearance_json"]),
        "personality": json.loads(row["personality_json"]),
        "backstory": row["backstory"],
        "greeting": row["greeting"],
        "system_prompt": row["system_prompt"],
        "boundaries": row["boundaries"],
        "backend_id": row["backend_id"],
        "mood": row["mood"],
        "relationship_level": row["relationship_level"],
        "affection": row["affection"],
        "is_preset": bool(row["is_preset"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
    if conn is not None:
        last_msg = conn.execute(
            "SELECT content, created_at FROM messages WHERE character_id = ? ORDER BY rowid DESC LIMIT 1",
            (row["id"],),
        ).fetchone()
        cnt = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE character_id = ?",
            (row["id"],),
        ).fetchone()[0]
        mem_cnt = conn.execute(
            "SELECT COUNT(*) FROM memories WHERE character_id = ?",
            (row["id"],),
        ).fetchone()[0]
        data["last_message"] = last_msg["content"] if last_msg else ""
        data["last_message_at"] = last_msg["created_at"] if last_msg else row["updated_at"]
        data["message_count"] = cnt
        data["memory_count"] = mem_cnt
    return data


def normalize_character_payload(payload: dict[str, Any], existing: dict[str, Any] | None = None) -> tuple[dict[str, Any] | None, str | None]:
    base = existing or {}
    name = str(payload.get("name", base.get("name", ""))).strip()
    if not name or len(name) > 60:
        return None, "Imię postaci jest wymagane (1-60 znaków)."

    raw_age = payload.get("age", base.get("age", 22))
    try:
        age = int(raw_age)
    except (TypeError, ValueError):
        return None, "Wiek musi być liczbą całkowitą."
    if age < 18 or age > 120:
        return None, "Wszystkie postacie muszą być pełnoletnie (wiek 18-120 lat)."

    raw_app = payload.get("appearance") or {}
    base_app = base.get("appearance", {})
    avatar_data = str(raw_app.get("avatar_data", base_app.get("avatar_data", ""))).strip()
    if len(avatar_data) > 4_000_000:
        return None, "Plik awatara jest za duży (maks. ~3 MB po kompresji)."

    appearance = {
        "hair_color": str(raw_app.get("hair_color", base_app.get("hair_color", "#3d2314")))[:32],
        "hair_style": str(raw_app.get("hair_style", base_app.get("hair_style", "falowane")))[:80],
        "eye_color": str(raw_app.get("eye_color", base_app.get("eye_color", "#4f7a5a")))[:32],
        "skin_tone": str(raw_app.get("skin_tone", base_app.get("skin_tone", "#f1c7b0")))[:32],
        "body_type": str(raw_app.get("body_type", base_app.get("body_type", "klasyczna")))[:60],
        "outfit": str(raw_app.get("outfit", base_app.get("outfit", "casualowy elegancki")))[:120],
        "accessories": str(raw_app.get("accessories", base_app.get("accessories", "")))[:120],
        "avatar_data": avatar_data,
    }

    raw_pers = payload.get("personality") or {}
    base_pers = base.get("personality", {})
    raw_traits = raw_pers.get("traits") or {}
    base_traits = base_pers.get("traits", {})
    traits = {
        "warmth": clamp_int(raw_traits.get("warmth", base_traits.get("warmth", 80)), 0, 100, 80),
        "humor": clamp_int(raw_traits.get("humor", base_traits.get("humor", 70)), 0, 100, 70),
        "mystery": clamp_int(raw_traits.get("mystery", base_traits.get("mystery", 50)), 0, 100, 50),
        "energy": clamp_int(raw_traits.get("energy", base_traits.get("energy", 75)), 0, 100, 75),
        "initiative": clamp_int(raw_traits.get("initiative", base_traits.get("initiative", 75)), 0, 100, 75),
    }

    raw_interests = raw_pers.get("interests", base_pers.get("interests", []))
    if isinstance(raw_interests, str):
        interests = [x.strip() for x in raw_interests.split(",") if x.strip()][:12]
    elif isinstance(raw_interests, list):
        interests = [str(x).strip()[:40] for x in raw_interests if str(x).strip()][:12]
    else:
        interests = []

    language = str(raw_pers.get("language", base_pers.get("language", "pl"))).lower()
    if language not in ("pl", "en"):
        language = "pl"

    personality = {
        "archetype": str(raw_pers.get("archetype", base_pers.get("archetype", "czuła i naturalna")))[:80],
        "traits": traits,
        "interests": interests,
        "voice_tone": str(raw_pers.get("voice_tone", base_pers.get("voice_tone", "ciepły i uważny")))[:100],
        "speaking_style": str(raw_pers.get("speaking_style", base_pers.get("speaking_style", "naturalny, z subtelnym roleplayem")))[:200],
        "language": language,
    }

    greeting = str(payload.get("greeting", base.get("greeting", ""))).strip()
    if not greeting:
        greeting = f"*uśmiecha się do Ciebie ciepło* Cześć! Jestem {name}. Miło Cię poznać — o czym chciałbyś dzisiaj porozmawiać?"

    char = {
        "name": name,
        "age": age,
        "tagline": str(payload.get("tagline", base.get("tagline", "")))[:240],
        "style": str(payload.get("style", base.get("style", "realistyczny")))[:40],
        "appearance": appearance,
        "personality": personality,
        "backstory": str(payload.get("backstory", base.get("backstory", "")))[:2000],
        "greeting": greeting[:600],
        "boundaries": str(payload.get("boundaries", base.get("boundaries", "Pełnoletnie postacie, szacunek i naturalna rozmowa.")))[:400],
        "backend_id": str(payload.get("backend_id", base.get("backend_id", "default")))[:64] or "default",
        "mood": str(payload.get("mood", base.get("mood", "ciepła")))[:40],
        "relationship_level": clamp_int(payload.get("relationship_level", base.get("relationship_level", 10)), 0, 100, 10),
        "affection": clamp_int(payload.get("affection", base.get("affection", 20)), 0, 100, 20),
    }

    custom_prompt = str(payload.get("system_prompt", "")).strip()
    if custom_prompt and payload.get("system_prompt") != base.get("system_prompt"):
        char["system_prompt"] = custom_prompt[:4000]
    elif existing and payload.get("system_prompt") is None and base.get("system_prompt"):
        char["system_prompt"] = base["system_prompt"]
    else:
        char["system_prompt"] = custom_prompt[:4000] if custom_prompt else build_system_prompt(char)

    return char, None


def extract_memories_from_text(text: str) -> list[tuple[str, str, int]]:
    patterns = [
        (r"\b(?:mam na imi[eę]|nazywam si[eę]|jestem)\s+([A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]{1,25})\b", "imię", 5, "Użytkownik ma na imię {0}"),
        (r"\bmy name is\s+([A-Z][a-z]{1,25})\b", "imię", 5, "Użytkownik ma na imię {0}"),
        (r"\b(?:mieszkam w|jestem z)\s+([A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż\- ]{2,30})", "lokalizacja", 4, "Mieszka w: {0}"),
        (r"\b(?:pracuj[eę] jako|jestem z zawodu)\s+([a-ząćęłńóśźżA-Z0-9 \-]{3,40})", "praca", 4, "Praca / zajęcie: {0}"),
        (r"\b(?:lubi[eę]|kocham|uwielbiam|interesuj[eę] si[eę])\s+([^.!?\n]{3,65})", "preferencje", 3, "Lubi / interesuje się: {0}"),
        (r"\bmam\s+(?:telefon|smartfon)\s+([^.!?\n]{3,45})", "sprzęt", 3, "Używa telefonu: {0}"),
    ]
    found: list[tuple[str, str, int]] = []
    for regex, category, importance, template in patterns:
        match = re.search(regex, text, re.IGNORECASE)
        if match:
            val = re.sub(r"\s+", " ", match.group(1)).strip(" ,.;:!?")
            if len(val) >= 2:
                found.append((template.format(val), category, importance))
    return found


def compute_mood_and_progress(user_text: str, char: dict[str, Any]) -> tuple[str, int, int]:
    low = user_text.lower()
    affection = int(char.get("affection", 20))
    rel = int(char.get("relationship_level", 10))
    mood = char.get("mood", "ciepła")

    if any(w in low for w in ("kocham", "piękna", "śliczna", "urocza", "tęskni", "buziak", "cudowna", "love", "cute")):
        affection = min(100, affection + 4)
        rel = min(100, rel + 2)
        mood = "czuła"
    elif any(w in low for w in ("haha", "xd", "żart", "zabawn", "uśmiech", "heheszki", "lol")):
        affection = min(100, affection + 2)
        rel = min(100, rel + 1)
        mood = "rozbawiona"
    elif any(w in low for w in ("sekret", "noc", "tajemnic", "marzen", "gwiazd")):
        affection = min(100, affection + 2)
        rel = min(100, rel + 1)
        mood = "zaintrygowana"
    elif any(w in low for w in ("smutn", "zmęczon", "ciężki dzień", "stres", "samotn", "źle")):
        affection = min(100, affection + 3)
        rel = min(100, rel + 1)
        mood = "opiekuńcza"
    else:
        affection = min(100, affection + 1)
        if random.random() < 0.35:
            rel = min(100, rel + 1)

    return mood, rel, affection


def generate_offline_reply(
    char: dict[str, Any],
    user_text: str,
    memories: list[dict[str, Any]],
    history: list[dict[str, Any]],
    user_name: str,
) -> str:
    pers = char.get("personality", {})
    traits = pers.get("traits", {})
    interests = pers.get("interests") or ["muzyka", "wieczorne spacery"]
    lang = pers.get("language", "pl")
    low = user_text.lower().strip()
    fav_topic = interests[0]
    sec_topic = interests[min(1, len(interests) - 1)]

    known_name = user_name
    for mem in memories:
        m = re.search(r"ma na imię\s+([^\s.,]+)", mem["fact"], re.IGNORECASE)
        if m:
            known_name = m.group(1)
            break

    last_replies = {m["content"] for m in history[-6:] if m.get("role") == "assistant"}
    warm = traits.get("warmth", 75) >= 70
    playful = traits.get("humor", 70) >= 70

    if lang == "en":
        candidates = [
            f"*smiles softly and leans closer* I love how you think, {known_name}. Tell me more — especially how this connects to what you enjoy most.",
            f"*eyes sparkling with curiosity* You always catch my attention, {known_name}. By the way, I was just thinking about {fav_topic} — what's your mood right now?",
            f"*tilts head thoughtfully* That sounds genuinely interesting. Let's take our time and explore that together.",
        ]
        for c in candidates:
            if c not in last_replies:
                return c
        return candidates[0]

    if re.search(r"\b(hej|cześć|siema|witaj|dzień dobry|dobry wieczór|elo)\b", low):
        options = [
            f"*uśmiecha się promiennie na Twój widok* Hej {known_name}! Dobrze, że znów tu jesteś. Co dzisiaj chodzi Ci po głowie?",
            f"*odgarnia włosy i spogląda na Ciebie ciepło* Cześć {known_name}! Właśnie myślałam o chwili relaksu przy temacie takim jak {fav_topic}. Jak się czujesz?",
        ]
    elif re.search(r"(zdjęcie|selfie|pokaż się|jak wyglądasz|wygląd|fotk)", low):
        app_d = char.get("appearance", {})
        options = [
            f"*uśmiecha się figlarnie i poprawia {app_d.get('outfit', 'strój')}* Wyobraź sobie teraz moje {app_d.get('eye_color', 'spojrzenie')} oczy i {app_d.get('hair_style', 'włosy')}. Możesz też kliknąć przycisk „Scena / Foto” nad czatem, a zapiszę nam nowy kadr w galerii!",
            f"*pozuje lekko w miękkim świetle* Dziś wybrałam {app_d.get('outfit', 'swobodny styl')}. Jeśli chcesz zobaczyć moją kartę lub zapisać nową scenę, zajrzyj do galerii w nagłówku czatu!",
        ]
    elif re.search(r"(kim jesteś|opowiedz o sobie|co lubisz|zainteresowania|twoja historia)", low):
        options = [
            f"*opiera podbródek na dłoni* Jestem {char['name']}, mam {char['age']} lat. {char.get('backstory', '')} Najbardziej kręci mnie {fav_topic} i {sec_topic}. A co Ciebie najbardziej wciąga wieczorami?",
        ]
    elif re.search(r"(smutn|zmęczon|ciężki|stres|samotn|źle się|padam)", low):
        options = [
            f"*siada bliżej Ciebie i mówi miękkim, spokojnym głosem* Chodź na chwilę, {known_name}. Nie musisz teraz wszystkiego dźwigać sam. Chcesz o tym pogadać, czy wolisz, żebym Cię trochę rozweseliła?",
            f"*patrzy na Ciebie z prawdziwą troską* Słyszę, że to był wymagający czas. Jestem tu dla Ciebie — opowiedz mi, co najbardziej Cię dziś zmęczyło.",
        ]
    elif re.search(r"(kocham|śliczna|piękna|urocza|tęsknię|lubię cię|buziak|jesteś super)", low):
        if warm:
            options = [
                f"*rumieni się lekko i patrzy Ci prosto w oczy* Nawet nie wiesz, jak miło mi to słyszeć, {known_name}... Przy Tobie bardzo szybko rośnie mi nastrój. Chcesz przejść do naszej wspólnej sceny wieczoru?",
                f"*uśmiecha się czule* Lubię tę bliskość między nami, {known_name}. Każda rozmowa z Tobą jest coraz bardziej nasza.",
            ]
        else:
            options = [
                f"*uśmiecha się tajemniczo* Odważnie zaczynasz, {known_name}... Podoba mi się ta pewność siebie. Zobaczymy, czym jeszcze mnie zaskoczysz.",
            ]
    elif re.search(r"(mam na imię|lubię|mieszkam|pracuję|uwielbiam|interesuję)", low):
        mem_hint = memories[-1]["fact"] if memories else "to, co mi właśnie zdradziłeś"
        options = [
            f"*zapamiętuje to uważnie z uśmiechem* Dobrze wiedzieć! Zapisałam sobie w pamięci: „{mem_hint}”. Dzięki temu będę znać Cię jeszcze lepiej, {known_name}.",
        ]
    elif "*" in user_text:
        options = [
            f"*odpowiada spojrzeniem pełnym uwagi i uśmiecha się miękko* Podoba mi się ten klimat, {known_name}. Co robimy dalej w tej scenie?",
            f"*przybliża się o krok w rytm tej chwili* Czuję, że między nami robi się naprawdę ciekawie. Prowadź dalej, {known_name}.",
        ]
    else:
        style_hook = "*puszcza oko z lekkim uśmiechem*" if playful else "*słucha Cię z pełną uwagą*"
        mem_note = ""
        if memories:
            sample_mem = random.choice(memories)["fact"]
            mem_note = f" Pamiętam też, że wspominałeś kiedyś: {sample_mem.lower()}."
        options = [
            f"{style_hook} Bardzo ciekawie to ująłeś, {known_name}.{mem_note} Gdy myślę o tym z perspektywy kogoś, kto uwielbia {fav_topic}, od razu widzę w tym drugie dno — co jest dla Ciebie w tym najważniejsze?",
            f"*uśmiecha się ciepło i kiwa głową* Wiesz, {known_name}, w takich rozmowach najbardziej cenię szczerość. Opowiesz mi więcej, jak to widzisz, albo przełączymy się na małą wspólną historię?",
            f"*patrzy na Ciebie zaciekawiona* Zatrzymałeś mnie tym na moment! Skoro już rozmawiamy tak otwarcie — co sprawiłoby Ci dzisiaj największą radość?",
        ]

    for opt in options:
        if opt not in last_replies:
            return opt
    return options[0] + " ✨"


def call_remote_llm(
    backend: dict[str, Any],
    char: dict[str, Any],
    history: list[dict[str, Any]],
    memories: list[dict[str, Any]],
    user_text: str,
    user_name: str,
) -> tuple[str | None, str | None]:
    kind = backend.get("kind", "offline")
    if kind == "offline":
        return None, None

    base_url = (backend.get("base_url") or "").rstrip("/")
    model = backend.get("model") or ""
    api_key = backend.get("api_key") or ""
    if not base_url or not model:
        return None, "Brak skonfigurowanego URL lub nazwy modelu."

    mem_block = ""
    if memories:
        mem_lines = "\n".join(f"- {m['fact']}" for m in memories[-8:])
        mem_block = f"\n\nZapamiętane fakty o użytkowniku ({user_name}):\n{mem_lines}"

    system_msg = (
        f"{char['system_prompt']}\n"
        f"Aktualny nastrój: {char['mood']}. Poziom relacji: {char['relationship_level']}/100."
        f"{mem_block}"
    )

    chat_messages = [{"role": "system", "content": system_msg}]
    for item in history[-12:]:
        role = item["role"] if item["role"] in ("user", "assistant") else "user"
        chat_messages.append({"role": role, "content": item["content"]})
    if not history or history[-1].get("content") != user_text:
        chat_messages.append({"role": "user", "content": user_text})

    try:
        if kind == "ollama":
            url = f"{base_url}/api/chat"
            payload = {
                "model": model,
                "messages": chat_messages,
                "stream": False,
                "options": {"temperature": 0.85},
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "POCO-Roj-Studio/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                reply = ((body.get("message") or {}).get("content") or "").strip()
                if reply:
                    return reply, None
                return None, "Pusta odpowiedź z Ollama."

        if kind == "openai":
            url = base_url if base_url.endswith("/chat/completions") else f"{base_url}/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "POCO-Roj-Studio/1.0",
            }
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            payload = {
                "model": model,
                "messages": chat_messages,
                "temperature": 0.85,
                "max_tokens": 500,
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                choices = body.get("choices") or []
                if choices:
                    reply = ((choices[0].get("message") or {}).get("content") or "").strip()
                    if reply:
                        return reply, None
                return None, "Pusta odpowiedź z API OpenAI-compatible."
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="ignore").strip()[:220]
        except Exception:  # noqa: BLE001
            detail = ""
        suffix = f" ({detail})" if detail else ""
        return None, f"HTTP {exc.code} z {backend['name']}{suffix}"
    except Exception as exc:  # noqa: BLE001
        return None, f"Brak połączenia z {backend['name']}: {exc}"

    return None, "Nieznany typ silnika."


def generate_scene_svg_data_url(char: dict[str, Any], prompt_text: str, mood: str) -> str:
    app_d = char.get("appearance", {})
    hair = app_d.get("hair_color", "#3d2314")
    eyes = app_d.get("eye_color", "#4f7a5a")
    skin = app_d.get("skin_tone", "#f1c7b0")
    style = char.get("style", "realistyczny")
    digest = hashlib.sha256(f"{char['id']}:{prompt_text}:{mood}".encode()).hexdigest()
    hue1 = int(digest[:2], 16) % 360
    hue2 = (hue1 + 42) % 360
    safe_name = re.sub(r"[<>&\"']", "", char["name"])
    safe_mood = re.sub(r"[<>&\"']", "", mood)
    safe_prompt = re.sub(r"[<>&\"']", "", prompt_text)[:46]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 520">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="hsl({hue1},34%,14%)"/>
      <stop offset="100%" stop-color="hsl({hue2},42%,22%)"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="38%" r="46%">
      <stop offset="0%" stop-color="#f2b8a2" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="420" height="520" fill="url(#bg)"/>
  <rect width="420" height="520" fill="url(#glow)"/>
  <circle cx="210" cy="195" r="95" fill="{hair}"/>
  <path d="M120 440 C125 320, 295 320, 300 440 Z" fill="#2a1d23"/>
  <rect x="184" y="255" width="52" height="55" rx="20" fill="{skin}"/>
  <ellipse cx="210" cy="198" rx="64" ry="76" fill="{skin}"/>
  <path d="M144 185 C148 115, 272 115, 276 185 C255 152, 165 152, 144 185 Z" fill="{hair}"/>
  <ellipse cx="184" cy="198" rx="10" ry="7" fill="#fff"/>
  <ellipse cx="236" cy="198" rx="10" ry="7" fill="#fff"/>
  <circle cx="184" cy="198" r="5" fill="{eyes}"/>
  <circle cx="236" cy="198" r="5" fill="{eyes}"/>
  <path d="M192 232 Q210 246 228 232" stroke="#b95868" stroke-width="4" fill="none" stroke-linecap="round"/>
  <rect x="20" y="425" width="380" height="75" rx="14" fill="rgba(13,11,12,0.78)" stroke="rgba(255,255,255,0.12)"/>
  <text x="36" y="452" fill="#f4ece8" font-family="sans-serif" font-size="18" font-weight="700">{safe_name} · {style}</text>
  <text x="36" y="476" fill="#e7c8a9" font-family="sans-serif" font-size="13">{safe_mood} · {safe_prompt}</text>
</svg>"""
    encoded = urllib.parse.quote(svg)
    return f"data:image/svg+xml;utf8,{encoded}"


class PocoRojApp:
    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or DEFAULT_DB_PATH
        init_db(self.db_path)

    def _conn(self) -> sqlite3.Connection:
        return get_conn(self.db_path)

    def get_settings(self) -> dict[str, str]:
        with DB_LOCK:
            conn = self._conn()
            try:
                rows = conn.execute("SELECT key, value FROM settings").fetchall()
                res = dict(DEFAULT_SETTINGS)
                for r in rows:
                    res[r["key"]] = r["value"]
                return res
            finally:
                conn.close()

    def update_settings(self, payload: dict[str, Any]) -> dict[str, str]:
        allowed = set(DEFAULT_SETTINGS.keys())
        with DB_LOCK:
            conn = self._conn()
            try:
                for k, v in payload.items():
                    if k in allowed:
                        val = str(v).strip()
                        if k == "image_api_key" and ("..." in val or val.startswith("*")):
                            continue
                        conn.execute(
                            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                            (k, val[:500]),
                        )
                conn.commit()
            finally:
                conn.close()
        out = self.get_settings()
        out["image_api_key_masked"] = mask_secret(out.get("image_api_key", ""))
        out["image_api_key_configured"] = "1" if out.get("image_api_key") else "0"
        out.pop("image_api_key", None)
        return out

    def list_backends(self, include_secrets: bool = False) -> list[dict[str, Any]]:
        with DB_LOCK:
            conn = self._conn()
            try:
                rows = conn.execute("SELECT * FROM backends ORDER BY rowid ASC").fetchall()
                items = []
                for r in rows:
                    d = {
                        "id": r["id"],
                        "name": r["name"],
                        "kind": r["kind"],
                        "base_url": r["base_url"],
                        "model": r["model"],
                        "is_enabled": bool(r["is_enabled"]),
                        "notes": r["notes"],
                        "updated_at": r["updated_at"],
                        "api_key_configured": bool(r["api_key"]),
                        "api_key_masked": mask_secret(r["api_key"]),
                    }
                    if include_secrets:
                        d["api_key"] = r["api_key"]
                    items.append(d)
                return items
            finally:
                conn.close()

    def save_backend(self, backend_id: str | None, payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        bid = (backend_id or payload.get("id") or "").strip()
        if not bid:
            bid = f"custom-{uuid.uuid4().hex[:8]}"
        name = str(payload.get("name", "")).strip()
        kind = str(payload.get("kind", "openai")).strip().lower()
        if not name:
            return None, "Nazwa silnika AI jest wymagana."
        if kind not in ("offline", "ollama", "openai"):
            return None, "Dozwolone typy silników: offline, ollama, openai."

        now = utc_now()
        with DB_LOCK:
            conn = self._conn()
            try:
                old = conn.execute("SELECT * FROM backends WHERE id = ?", (bid,)).fetchone()
                new_key = payload.get("api_key")
                if new_key is None or (isinstance(new_key, str) and ("..." in new_key or set(new_key) == {"*"})):
                    final_key = old["api_key"] if old else ""
                else:
                    final_key = str(new_key).strip()[:300]

                conn.execute(
                    """
                    INSERT OR REPLACE INTO backends
                    (id, name, kind, base_url, model, api_key, is_enabled, notes, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bid,
                        name[:80],
                        kind,
                        str(payload.get("base_url", old["base_url"] if old else "")).strip()[:300],
                        str(payload.get("model", old["model"] if old else "")).strip()[:120],
                        final_key,
                        1 if payload.get("is_enabled", True) else 0,
                        str(payload.get("notes", old["notes"] if old else "")).strip()[:300],
                        now,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        for item in self.list_backends():
            if item["id"] == bid:
                return item, None
        return None, "Nie udało się zapisać silnika."

    def test_backend(self, backend_id: str) -> dict[str, Any]:
        backends = {b["id"]: b for b in self.list_backends(include_secrets=True)}
        b = backends.get(backend_id)
        if not b:
            return {"ok": False, "message": "Nie znaleziono silnika."}
        if b["kind"] == "offline":
            return {"ok": True, "message": "Wbudowany silnik POCO Rój Offline działa lokalnie (0 ms opóźnienia)."}
        base_url = b["base_url"].rstrip("/")
        if not base_url:
            return {"ok": False, "message": "Podaj adres URL serwera AI."}
        try:
            base_headers = {
                "Accept": "application/json",
                "User-Agent": "POCO-Roj-Studio/1.0",
            }
            if b["kind"] == "ollama":
                req = urllib.request.Request(f"{base_url}/api/tags", headers=base_headers, method="GET")
                with urllib.request.urlopen(req, timeout=5) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    models = [m.get("name") for m in data.get("models", [])[:6]]
                    return {"ok": True, "message": f"Połączono z Ollama. Modele: {', '.join(models) or 'brak pobranych'}."}
            headers = dict(base_headers)
            if b.get("api_key"):
                headers["Authorization"] = f"Bearer {b['api_key']}"
            models_base = base_url[:-len("/chat/completions")] if base_url.endswith("/chat/completions") else base_url
            req = urllib.request.Request(f"{models_base}/models", headers=headers, method="GET")
            with urllib.request.urlopen(req, timeout=8) as resp:
                if 200 <= resp.status < 300:
                    data = json.loads(resp.read().decode("utf-8") or "{}")
                    model_ids = [str(m.get("id")) for m in (data.get("data") or []) if isinstance(m, dict) and m.get("id")]
                    chosen = b.get("model", "")
                    if model_ids and chosen and chosen not in model_ids:
                        sample = ", ".join(model_ids[:4])
                        return {
                            "ok": False,
                            "message": f"Klucz działa, ale model '{chosen}' nie jest dostępny! Dostępne np.: {sample}",
                        }
                    return {"ok": True, "message": f"Połączono z API ({chosen})."}
                return {"ok": False, "message": f"Status HTTP {resp.status}"}
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", errors="ignore").strip()[:200]
            except Exception:  # noqa: BLE001
                detail = ""
            extra = f" — {detail}" if detail else ""
            return {"ok": False, "message": f"Nie udało się połączyć: HTTP {exc.code} {exc.reason}{extra}"}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "message": f"Nie udało się połączyć: {exc}"}

    def list_characters(self) -> list[dict[str, Any]]:
        with DB_LOCK:
            conn = self._conn()
            try:
                rows = conn.execute("SELECT * FROM characters ORDER BY is_preset ASC, updated_at DESC").fetchall()
                return [row_to_character(r, conn) for r in rows]
            finally:
                conn.close()

    def get_character(self, char_id: str) -> dict[str, Any] | None:
        with DB_LOCK:
            conn = self._conn()
            try:
                row = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
                return row_to_character(row, conn) if row else None
            finally:
                conn.close()

    def create_character(self, payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        char, err = normalize_character_payload(payload)
        if err or char is None:
            return None, err
        cid = f"model-{uuid.uuid4().hex[:8]}"
        now = utc_now()
        with DB_LOCK:
            conn = self._conn()
            try:
                conn.execute(
                    """
                    INSERT INTO characters
                    (id, name, age, tagline, style, appearance_json, personality_json,
                     backstory, greeting, system_prompt, boundaries, backend_id,
                     mood, relationship_level, affection, is_preset, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
                    """,
                    (
                        cid,
                        char["name"],
                        char["age"],
                        char["tagline"],
                        char["style"],
                        json.dumps(char["appearance"], ensure_ascii=False),
                        json.dumps(char["personality"], ensure_ascii=False),
                        char["backstory"],
                        char["greeting"],
                        char["system_prompt"],
                        char["boundaries"],
                        char["backend_id"],
                        char["mood"],
                        char["relationship_level"],
                        char["affection"],
                        now,
                        now,
                    ),
                )
                conn.execute(
                    """
                    INSERT INTO messages (id, character_id, role, content, mood_tag, engine_used, created_at)
                    VALUES (?, ?, 'assistant', ?, ?, 'greeting', ?)
                    """,
                    (str(uuid.uuid4()), cid, char["greeting"], char["mood"], now),
                )
                conn.commit()
            finally:
                conn.close()
        return self.get_character(cid), None

    def update_character(self, char_id: str, payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        existing = self.get_character(char_id)
        if not existing:
            return None, "Nie znaleziono modelu postaci."
        char, err = normalize_character_payload(payload, existing=existing)
        if err or char is None:
            return None, err
        now = utc_now()
        with DB_LOCK:
            conn = self._conn()
            try:
                conn.execute(
                    """
                    UPDATE characters SET
                    name = ?, age = ?, tagline = ?, style = ?,
                    appearance_json = ?, personality_json = ?,
                    backstory = ?, greeting = ?, system_prompt = ?,
                    boundaries = ?, backend_id = ?, mood = ?,
                    relationship_level = ?, affection = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        char["name"],
                        char["age"],
                        char["tagline"],
                        char["style"],
                        json.dumps(char["appearance"], ensure_ascii=False),
                        json.dumps(char["personality"], ensure_ascii=False),
                        char["backstory"],
                        char["greeting"],
                        char["system_prompt"],
                        char["boundaries"],
                        char["backend_id"],
                        char["mood"],
                        char["relationship_level"],
                        char["affection"],
                        now,
                        char_id,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        return self.get_character(char_id), None

    def delete_character(self, char_id: str) -> bool:
        with DB_LOCK:
            conn = self._conn()
            try:
                cur = conn.execute("DELETE FROM characters WHERE id = ?", (char_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def clone_character(self, char_id: str) -> dict[str, Any] | None:
        src = self.get_character(char_id)
        if not src:
            return None
        clone_payload = dict(src)
        clone_payload["name"] = f"{src['name']} (Kopia)"[:60]
        created, _ = self.create_character(clone_payload)
        return created

    def export_character(self, char_id: str) -> dict[str, Any] | None:
        char = self.get_character(char_id)
        if not char:
            return None
        return {
            "spec": "poco-roj-card-v1",
            "exported_at": utc_now(),
            "character": char,
            "memories": self.list_memories(char_id),
        }

    def import_character(self, card: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        payload = card.get("character") if isinstance(card.get("character"), dict) else card
        if not isinstance(payload, dict):
            return None, "Nieprawidłowy format karty postaci JSON."
        created, err = self.create_character(payload)
        if err or not created:
            return None, err
        raw_memories = card.get("memories") if isinstance(card.get("memories"), list) else []
        for mem in raw_memories[:25]:
            if isinstance(mem, dict) and mem.get("fact"):
                self.add_memory(created["id"], str(mem["fact"]), str(mem.get("category", "import")), int(mem.get("importance", 3)))
        return self.get_character(created["id"]), None

    def list_messages(self, char_id: str) -> list[dict[str, Any]]:
        with DB_LOCK:
            conn = self._conn()
            try:
                rows = conn.execute(
                    "SELECT * FROM messages WHERE character_id = ? ORDER BY rowid ASC",
                    (char_id,),
                ).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

    def reset_messages(self, char_id: str) -> list[dict[str, Any]] | None:
        char = self.get_character(char_id)
        if not char:
            return None
        now = utc_now()
        with DB_LOCK:
            conn = self._conn()
            try:
                conn.execute("DELETE FROM messages WHERE character_id = ?", (char_id,))
                conn.execute(
                    """
                    INSERT INTO messages (id, character_id, role, content, mood_tag, engine_used, created_at)
                    VALUES (?, ?, 'assistant', ?, ?, 'greeting', ?)
                    """,
                    (str(uuid.uuid4()), char_id, char["greeting"], char["mood"], now),
                )
                conn.commit()
            finally:
                conn.close()
        return self.list_messages(char_id)

    def list_memories(self, char_id: str) -> list[dict[str, Any]]:
        with DB_LOCK:
            conn = self._conn()
            try:
                rows = conn.execute(
                    "SELECT * FROM memories WHERE character_id = ? ORDER BY importance DESC, rowid DESC",
                    (char_id,),
                ).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

    def add_memory(self, char_id: str, fact: str, category: str = "ogólne", importance: int = 3) -> dict[str, Any] | None:
        clean_fact = fact.strip()[:240]
        if not clean_fact:
            return None
        mid = str(uuid.uuid4())
        now = utc_now()
        with DB_LOCK:
            conn = self._conn()
            try:
                dup = conn.execute(
                    "SELECT id FROM memories WHERE character_id = ? AND lower(fact) = lower(?)",
                    (char_id, clean_fact),
                ).fetchone()
                if dup:
                    return None
                conn.execute(
                    """
                    INSERT INTO memories (id, character_id, fact, category, importance, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (mid, char_id, clean_fact, category[:32], clamp_int(importance, 1, 5, 3), now),
                )
                conn.commit()
                row = conn.execute("SELECT * FROM memories WHERE id = ?", (mid,)).fetchone()
                return dict(row) if row else None
            finally:
                conn.close()

    def delete_memory(self, mem_id: str) -> bool:
        with DB_LOCK:
            conn = self._conn()
            try:
                cur = conn.execute("DELETE FROM memories WHERE id = ?", (mem_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def list_gallery(self, char_id: str) -> list[dict[str, Any]]:
        with DB_LOCK:
            conn = self._conn()
            try:
                rows = conn.execute(
                    "SELECT * FROM gallery WHERE character_id = ? ORDER BY rowid DESC",
                    (char_id,),
                ).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

    def create_gallery_item(self, char_id: str, payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        char = self.get_character(char_id)
        if not char:
            return None, "Nie znaleziono postaci."
        title = str(payload.get("title", "Nowa scena")).strip()[:80] or "Nowa scena"
        prompt = str(payload.get("prompt", "")).strip()[:500]
        if not prompt:
            app_d = char.get("appearance", {})
            prompt = f"{char['name']}, {char['style']}, {app_d.get('outfit', '')}, nastrój {char['mood']}"
        image_data = str(payload.get("image_data", "")).strip()
        if not image_data:
            image_data = generate_scene_svg_data_url(char, prompt, char["mood"])
        gid = str(uuid.uuid4())
        now = utc_now()
        with DB_LOCK:
            conn = self._conn()
            try:
                conn.execute(
                    """
                    INSERT INTO gallery (id, character_id, title, prompt, image_data, mood, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (gid, char_id, title, prompt, image_data, char["mood"], now),
                )
                conn.commit()
                row = conn.execute("SELECT * FROM gallery WHERE id = ?", (gid,)).fetchone()
                return dict(row) if row else None, None
            finally:
                conn.close()

    def delete_gallery_item(self, item_id: str) -> bool:
        with DB_LOCK:
            conn = self._conn()
            try:
                cur = conn.execute("DELETE FROM gallery WHERE id = ?", (item_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def chat(self, char_id: str, user_text: str) -> tuple[dict[str, Any] | None, str | None]:
        char = self.get_character(char_id)
        if not char:
            return None, "Nie znaleziono postaci."
        clean_text = user_text.strip()
        if not clean_text:
            return None, "Wiadomość nie może być pusta."

        settings = self.get_settings()
        user_name = settings.get("user_name") or "Twórca"

        now = utc_now()
        user_msg_id = str(uuid.uuid4())
        with DB_LOCK:
            conn = self._conn()
            try:
                conn.execute(
                    """
                    INSERT INTO messages (id, character_id, role, content, mood_tag, engine_used, created_at)
                    VALUES (?, ?, 'user', ?, '', 'user', ?)
                    """,
                    (user_msg_id, char_id, clean_text, now),
                )
                conn.commit()
            finally:
                conn.close()

        new_memories = []
        for fact, category, importance in extract_memories_from_text(clean_text):
            saved = self.add_memory(char_id, fact, category, importance)
            if saved:
                new_memories.append(saved)

        memories = self.list_memories(char_id)
        history = self.list_messages(char_id)

        backend_id = char["backend_id"]
        if backend_id == "default":
            backend_id = settings.get("default_backend_id", "offline-pl")
        backends = {b["id"]: b for b in self.list_backends(include_secrets=True)}
        backend = backends.get(backend_id) or backends.get("offline-pl") or DEFAULT_BACKENDS[0]

        reply_text = None
        fallback_reason = None
        engine_used = backend["name"]

        if backend["kind"] != "offline" and backend.get("is_enabled", True):
            reply_text, fallback_reason = call_remote_llm(backend, char, history, memories, clean_text, user_name)

        if not reply_text:
            if backend["kind"] != "offline" and not fallback_reason:
                fallback_reason = "Silnik wyłączony — użyto trybu offline."
            reply_text = generate_offline_reply(char, clean_text, memories, history, user_name)
            engine_used = "POCO Rój Offline"

        new_mood, new_rel, new_affection = compute_mood_and_progress(clean_text, char)
        reply_time = utc_now()
        assistant_msg_id = str(uuid.uuid4())

        with DB_LOCK:
            conn = self._conn()
            try:
                conn.execute(
                    """
                    INSERT INTO messages (id, character_id, role, content, mood_tag, engine_used, created_at)
                    VALUES (?, ?, 'assistant', ?, ?, ?, ?)
                    """,
                    (assistant_msg_id, char_id, reply_text, new_mood, engine_used, reply_time),
                )
                conn.execute(
                    """
                    UPDATE characters SET mood = ?, relationship_level = ?, affection = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (new_mood, new_rel, new_affection, reply_time, char_id),
                )
                conn.commit()
            finally:
                conn.close()

        return {
            "user_message": {"id": user_msg_id, "role": "user", "content": clean_text, "created_at": now},
            "assistant_message": {
                "id": assistant_msg_id,
                "role": "assistant",
                "content": reply_text,
                "mood_tag": new_mood,
                "engine_used": engine_used,
                "created_at": reply_time,
            },
            "character": self.get_character(char_id),
            "new_memories": new_memories,
            "fallback_reason": fallback_reason,
        }, None

    def swarm_discuss(self, character_ids: list[str], topic: str) -> tuple[dict[str, Any] | None, str | None]:
        clean_topic = topic.strip()
        if not clean_topic:
            return None, "Podaj temat lub scenę dla Roju."
        if not character_ids:
            return None, "Wybierz przynajmniej jedną postać do Roju."

        responses = []
        for cid in character_ids[:4]:
            res, err = self.chat(cid, f"[Scena Roju] {clean_topic}")
            if not err and res:
                responses.append(
                    {
                        "character_id": cid,
                        "character_name": res["character"]["name"],
                        "style": res["character"]["style"],
                        "mood": res["character"]["mood"],
                        "reply": res["assistant_message"]["content"],
                        "engine_used": res["assistant_message"]["engine_used"],
                    }
                )
        if not responses:
            return None, "Nie znaleziono wybranych postaci."
        return {"topic": clean_topic, "responses": responses}, None


def make_handler(app_instance: PocoRojApp) -> type[http.server.BaseHTTPRequestHandler]:
    class Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            if os.environ.get("POCO_ROJ_QUIET") != "1":
                super().log_message(format, *args)

        def _send_json(self, status: int, payload: Any) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> tuple[dict[str, Any] | None, str | None]:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return None, "Nieprawidłowy Content-Length."
            if length <= 0:
                return {}, None
            if length > MAX_BODY_BYTES:
                return None, "Przekroczono maksymalny rozmiar żądania (10 MB)."
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    return None, "Oczekiwano obiektu JSON."
                return data, None
            except Exception:  # noqa: BLE001
                return None, "Nieprawidłowy JSON."

        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            if path == "/" or path == "/index.html":
                if not INDEX_PATH.exists():
                    self._send_json(500, {"error": "Brak pliku index.html"})
                    return
                html_bytes = INDEX_PATH.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.end_headers()
                self.wfile.write(html_bytes)
                return

            if path == "/api/health":
                settings = app_instance.get_settings()
                chars = app_instance.list_characters()
                self._send_json(
                    200,
                    {
                        "status": "ok",
                        "app": "POCO Rój Studio",
                        "termux": "com.termux" in os.environ.get("PREFIX", ""),
                        "character_count": len(chars),
                        "default_backend_id": settings.get("default_backend_id", "offline-pl"),
                    },
                )
                return

            if path == "/api/characters":
                self._send_json(200, {"characters": app_instance.list_characters()})
                return

            if path == "/api/backends":
                self._send_json(200, {"backends": app_instance.list_backends(include_secrets=False)})
                return

            if path == "/api/settings":
                s = app_instance.get_settings()
                s["image_api_key_masked"] = mask_secret(s.get("image_api_key", ""))
                s["image_api_key_configured"] = "1" if s.get("image_api_key") else "0"
                s.pop("image_api_key", None)
                self._send_json(200, {"settings": s})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)", path)
            if m:
                char = app_instance.get_character(urllib.parse.unquote(m.group(1)))
                if not char:
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(200, {"character": char})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/export", path)
            if m:
                card = app_instance.export_character(urllib.parse.unquote(m.group(1)))
                if not card:
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(200, card)
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/messages", path)
            if m:
                cid = urllib.parse.unquote(m.group(1))
                if not app_instance.get_character(cid):
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(200, {"messages": app_instance.list_messages(cid)})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/memories", path)
            if m:
                cid = urllib.parse.unquote(m.group(1))
                if not app_instance.get_character(cid):
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(200, {"memories": app_instance.list_memories(cid)})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/gallery", path)
            if m:
                cid = urllib.parse.unquote(m.group(1))
                if not app_instance.get_character(cid):
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(200, {"gallery": app_instance.list_gallery(cid)})
                return

            self._send_json(404, {"error": "Nieznany endpoint."})

        def do_POST(self) -> None:  # noqa: N802
            path = urllib.parse.urlparse(self.path).path
            body, err = self._read_json()
            if err or body is None:
                self._send_json(400, {"error": err})
                return

            if path == "/api/characters":
                char, cerr = app_instance.create_character(body)
                if cerr or not char:
                    self._send_json(400, {"error": cerr})
                    return
                self._send_json(201, {"character": char})
                return

            if path == "/api/characters/import":
                char, cerr = app_instance.import_character(body)
                if cerr or not char:
                    self._send_json(400, {"error": cerr})
                    return
                self._send_json(201, {"character": char})
                return

            if path == "/api/backends":
                item, berr = app_instance.save_backend(None, body)
                if berr or not item:
                    self._send_json(400, {"error": berr})
                    return
                self._send_json(201, {"backend": item})
                return

            if path == "/api/swarm/discuss":
                cids = body.get("character_ids") or []
                topic = str(body.get("topic", ""))
                res, serr = app_instance.swarm_discuss([str(x) for x in cids], topic)
                if serr or not res:
                    self._send_json(400, {"error": serr})
                    return
                self._send_json(200, res)
                return

            m = re.fullmatch(r"/api/backends/([^/]+)/test", path)
            if m:
                res = app_instance.test_backend(urllib.parse.unquote(m.group(1)))
                self._send_json(200, res)
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/clone", path)
            if m:
                cloned = app_instance.clone_character(urllib.parse.unquote(m.group(1)))
                if not cloned:
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(201, {"character": cloned})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/chat", path)
            if m:
                cid = urllib.parse.unquote(m.group(1))
                res, cerr = app_instance.chat(cid, str(body.get("message", "")))
                if cerr or not res:
                    status = 404 if cerr == "Nie znaleziono postaci." else 400
                    self._send_json(status, {"error": cerr})
                    return
                self._send_json(200, res)
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/memories", path)
            if m:
                cid = urllib.parse.unquote(m.group(1))
                if not app_instance.get_character(cid):
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                mem = app_instance.add_memory(
                    cid,
                    str(body.get("fact", "")),
                    str(body.get("category", "własne")),
                    clamp_int(body.get("importance", 3), 1, 5, 3),
                )
                if not mem:
                    self._send_json(400, {"error": "Podaj nową, niepustą treść wspomnienia."})
                    return
                self._send_json(201, {"memory": mem})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/gallery", path)
            if m:
                cid = urllib.parse.unquote(m.group(1))
                item, gerr = app_instance.create_gallery_item(cid, body)
                if gerr or not item:
                    self._send_json(404 if gerr == "Nie znaleziono postaci." else 400, {"error": gerr})
                    return
                self._send_json(201, {"item": item})
                return

            self._send_json(404, {"error": "Nieznany endpoint."})

        def do_PUT(self) -> None:  # noqa: N802
            path = urllib.parse.urlparse(self.path).path
            body, err = self._read_json()
            if err or body is None:
                self._send_json(400, {"error": err})
                return

            if path == "/api/settings":
                self._send_json(200, {"settings": app_instance.update_settings(body)})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)", path)
            if m:
                char, cerr = app_instance.update_character(urllib.parse.unquote(m.group(1)), body)
                if cerr or not char:
                    status = 404 if cerr == "Nie znaleziono modelu postaci." else 400
                    self._send_json(status, {"error": cerr})
                    return
                self._send_json(200, {"character": char})
                return

            m = re.fullmatch(r"/api/backends/([^/]+)", path)
            if m:
                item, berr = app_instance.save_backend(urllib.parse.unquote(m.group(1)), body)
                if berr or not item:
                    self._send_json(400, {"error": berr})
                    return
                self._send_json(200, {"backend": item})
                return

            self._send_json(404, {"error": "Nieznany endpoint."})

        def do_DELETE(self) -> None:  # noqa: N802
            path = urllib.parse.urlparse(self.path).path

            m = re.fullmatch(r"/api/characters/([^/]+)", path)
            if m:
                if app_instance.delete_character(urllib.parse.unquote(m.group(1))):
                    self._send_json(200, {"ok": True})
                else:
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                return

            m = re.fullmatch(r"/api/characters/([^/]+)/messages", path)
            if m:
                msgs = app_instance.reset_messages(urllib.parse.unquote(m.group(1)))
                if msgs is None:
                    self._send_json(404, {"error": "Nie znaleziono postaci."})
                    return
                self._send_json(200, {"messages": msgs})
                return

            m = re.fullmatch(r"/api/memories/([^/]+)", path)
            if m:
                if app_instance.delete_memory(urllib.parse.unquote(m.group(1))):
                    self._send_json(200, {"ok": True})
                else:
                    self._send_json(404, {"error": "Nie znaleziono wspomnienia."})
                return

            m = re.fullmatch(r"/api/gallery/([^/]+)", path)
            if m:
                if app_instance.delete_gallery_item(urllib.parse.unquote(m.group(1))):
                    self._send_json(200, {"ok": True})
                else:
                    self._send_json(404, {"error": "Nie znaleziono elementu galerii."})
                return

            self._send_json(404, {"error": "Nieznany endpoint."})

    return Handler


def create_server(host: str = "0.0.0.0", port: int = 8787, db_path: Path | None = None) -> http.server.ThreadingHTTPServer:
    app_instance = PocoRojApp(db_path=db_path)
    handler = make_handler(app_instance)
    server = http.server.ThreadingHTTPServer((host, port), handler)
    server.daemon_threads = True
    return server


def get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:  # noqa: BLE001
        return "127.0.0.1"


def main() -> None:
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8787"))
    server = create_server(host=host, port=port)
    lan_ip = get_lan_ip()
    print(f"POCO Rój Studio uruchomione!")
    print(f" -> Na telefonie (Poco X6 Pro): http://127.0.0.1:{port}")
    print(f" -> W sieci lokalnej Wi-Fi:    http://{lan_ip}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nZamykanie serwera POCO Rój...")
        server.shutdown()


if __name__ == "__main__":
    main()
