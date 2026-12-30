# -*- coding: utf-8 -*-
"""Массовая замена имени во вложенных папках, именах файлов и текстах.
Python 3.8+, без дополнительных библиотек.
"""
from pathlib import Path
import codecs
import json
import os
import re
import tempfile
import uuid
import zipfile
from datetime import datetime

# ================= НАСТРОЙКИ =================
ROOT_DIR = None              # None — папка скрипта; или r"M:\JavaProjects\MyMod"
OLD_NAME = "kelm_common"      # Что заменить
NEW_NAME = "scarlet_kelm"       # На что заменить

DRY_RUN = False               # True — только показать изменения; False — применить
RENAME_FILES = True          # Переименовывать файлы (включая PNG)
RENAME_FOLDERS = True        # Переименовывать вложенные папки
REPLACE_CONTENT = True        # Заменять название внутри текстовых файлов
REPLACE_UPPERCASE = True      # Заменять также KELM_COMMON в Java-константах
CREATE_BACKUP = True         # Архив старых текстов и списка переименований

# Пропускаем служебные папки и кэш. Можно изменить этот список.
EXCLUDED_DIRS = {".git", ".gradle", ".idea", "build", "run", "out", ".venv", "__pycache__", "node_modules"}
# Содержимое этих файлов не меняется (их имена менять можно).
BINARY_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico",
                     ".zip", ".jar", ".class", ".gz", ".7z", ".rar", ".exe",
                     ".dll", ".so", ".ogg", ".mp3", ".wav", ".mp4", ".pdf",
                     ".nbt", ".mca", ".dat", ".bin"}
# =============================================

SCRIPT = Path(__file__).resolve()

def is_link(path):
    return (path.is_symlink() or bool(getattr(path, "is_junction", lambda: False)())
            or bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400))

def replace_function():
    pairs = {OLD_NAME: NEW_NAME}
    if REPLACE_UPPERCASE and OLD_NAME.upper() != OLD_NAME:
        pairs[OLD_NAME.upper()] = NEW_NAME.upper()
    pattern = re.compile("|".join(re.escape(k) for k in sorted(pairs, key=len, reverse=True)))
    return lambda text: pattern.sub(lambda m: pairs[m.group()], text)

def read_text_bytes(path):
    data = path.read_bytes()
    # Сохраняем исходную кодировку, BOM и переводы строк.
    for bom, encoding in ((codecs.BOM_UTF32_LE, "utf-32-le"),
                          (codecs.BOM_UTF32_BE, "utf-32-be"),
                          (codecs.BOM_UTF16_LE, "utf-16-le"),
                          (codecs.BOM_UTF16_BE, "utf-16-be"),
                          (codecs.BOM_UTF8, "utf-8")):
        if data.startswith(bom):
            break
    else:
        bom, encoding = b"", "utf-8"
    try:
        text = data[len(bom):].decode(encoding)
    except UnicodeError:
        return None
    if any(ord(c) < 32 and c not in "\r\n\t" for c in text):
        return None
    return data, text, bom, encoding

def safe_name(name):
    if (not name or name in (".", "..") or name[-1] in " ." or
        re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or
        re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", name.split(".")[0], re.I)):
        raise ValueError(f"Недопустимое имя файла/папки: {name!r}")

def atomic_write(path, data):
    fd, temp = tempfile.mkstemp(prefix=".rename_", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.chmod(temp, path.stat().st_mode)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def main():
    if not OLD_NAME or OLD_NAME == NEW_NAME:
        raise ValueError("Укажи разные старое и новое названия; старое не должно быть пустым.")
    root = Path(ROOT_DIR).expanduser().resolve() if ROOT_DIR else SCRIPT.parent
    if not root.is_dir():
        raise ValueError(f"Папка не найдена: {root}")
    replace = replace_function()
    edits, renames, errors = [], [], []
    skipped = 0

    # Сначала составляем план. До окончания проверки никаких изменений нет.
    for directory, dirs, files in os.walk(root, followlinks=False):
        folder = Path(directory)
        dirs[:] = [n for n in dirs if n not in EXCLUDED_DIRS and not is_link(folder / n)]
        entries = [(n, True) for n in dirs] + [(n, False) for n in files]
        existing = {p.name.casefold(): p.name for p in folder.iterdir()}
        reserved = {}
        for name, is_dir in entries:
            path = folder / name
            if is_link(path) or path == SCRIPT or name in EXCLUDED_DIRS or name.startswith(".rename_backup_"):
                continue
            if not is_dir and not path.is_file():
                continue
            new_name = replace(name) if (RENAME_FOLDERS if is_dir else RENAME_FILES) else name
            if new_name != name:
                safe_name(new_name)
                key = new_name.casefold()
                if ((key in existing and existing[key] != name) or
                    (key in reserved and reserved[key] != name)):
                    errors.append(f"{path.relative_to(root)} -> {new_name}: имя уже занято")
                reserved[key] = name
                renames.append((path, path.with_name(new_name)))

            if not is_dir and REPLACE_CONTENT and path.suffix.lower() not in BINARY_EXTENSIONS:
                result = read_text_bytes(path)
                if result is None:
                    skipped += 1
                    continue
                old_bytes, text, bom, encoding = result
                updated = replace(text)
                if text != updated:
                    edits.append((path, old_bytes, bom + updated.encode(encoding)))

    print(f"Папка: {root}")
    for path, _, _ in edits:
        print(f"[ТЕКСТ] {path.relative_to(root)}")
    for path, dest in renames:
        print(f"[ИМЯ]   {path.relative_to(root)} -> {dest.name}")
    print(f"Текстов: {len(edits)}; переименований: {len(renames)}; пропущено нечитаемых/двоичных: {skipped}")
    if errors:
        raise ValueError("Конфликт имён, запись отменена:\n" + "\n".join(errors))
    if DRY_RUN:
        print("Предпросмотр. Ничего не изменено. Для записи поставь DRY_RUN = False.")
        return
    if not edits and not renames:
        return

    if CREATE_BACKUP:
        backup = root / (".rename_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".zip")
        with zipfile.ZipFile(backup, "x", zipfile.ZIP_DEFLATED) as z:
            for path, original, _ in edits:
                z.writestr("texts/" + path.relative_to(root).as_posix(), original)
            z.writestr("renames.json", json.dumps([
                [str(path.relative_to(root)), str(dest.relative_to(root))]
                for path, dest in renames
            ], ensure_ascii=False, indent=2))
        print(f"Резервная копия: {backup.name}")

    # Сначала содержимое, затем имена. Вложенные папки — до родительских.
    for path, original, updated in edits:
        if path.read_bytes() != original:
            raise RuntimeError(f"Файл изменился после проверки: {path}")
        atomic_write(path, updated)
    for path, dest in sorted(renames, key=lambda pair: len(pair[0].parts), reverse=True):
        if dest.exists() and not (path.name.casefold() == dest.name.casefold() and path.samefile(dest)):
            raise FileExistsError(f"Имя уже занято: {dest}")
        if os.name == "nt" and path.name.casefold() == dest.name.casefold():
            temp = path.with_name(".rename_" + uuid.uuid4().hex)
            path.rename(temp)
            try:
                temp.rename(dest)
            except OSError:
                temp.rename(path)
                raise
        else:
            path.rename(dest)
    print("Готово!")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Ошибка: {error}")
        print("Если запись уже началась, проверь изменения и резервную копию.")
        raise SystemExit(1)
