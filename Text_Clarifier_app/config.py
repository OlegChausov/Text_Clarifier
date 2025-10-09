from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
RAW_TEXT_DIR = STATIC_DIR / "raw_text"
INITIAL_JSON_DIR = STATIC_DIR / "initial_json"
ANSWER_JSON_DIR = STATIC_DIR / "answer_json"
IMAGES_DIR = STATIC_DIR / "images"
