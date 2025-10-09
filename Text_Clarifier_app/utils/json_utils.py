import aiofiles.os
import json
from pathlib import Path
import aiofiles
from Text_Clarifier_app.models import Text
from Text_Clarifier_app.config import INITIAL_JSON_DIR

async def make_initial_json(text_obj: Text, folder: str = INITIAL_JSON_DIR) -> Path:
    data = {
        "id": text_obj.id if text_obj.id is not None else 0,
        "filename": text_obj.filename,
        "autor": text_obj.autor,
        "content": text_obj.content,
        "created_at": text_obj.created_at.isoformat(),
        "status": text_obj.status,
        "owner_id": text_obj.owner_id,
        "query_json_uuid_name": text_obj.query_json_uuid_name
    }

    path = Path(folder) / f"{text_obj.query_json_uuid_name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)

    async with aiofiles.open(path, "w", encoding="utf-8") as f:
        await f.write(json.dumps(data, ensure_ascii=False, indent=2))

    return path




async def delete_initial_json(uuid_name: str, folder: str = INITIAL_JSON_DIR) -> bool:
    path = Path(folder) / f"{uuid_name}.json"
    try:
        await aiofiles.os.remove(path)
        return True
    except FileNotFoundError:
        return False



async def patch_initial_json_bulk(text_obj: Text, updates: dict) -> bool:
    path = Path(INITIAL_JSON_DIR) / f"{text_obj.query_json_uuid_name}.json"
    if not path.exists():
        return False

    async with aiofiles.open(path, "r", encoding="utf-8") as f:
        raw = await f.read()
        data = json.loads(raw)

    # Обновляем все переданные поля
    data.update(updates)

    async with aiofiles.open(path, "w", encoding="utf-8") as f:
        await f.write(json.dumps(data, ensure_ascii=False, indent=2))

    return True

