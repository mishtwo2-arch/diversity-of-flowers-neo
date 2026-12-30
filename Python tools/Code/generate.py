import re
from pathlib import Path


# ========== НАСТРОЙКИ (Minecraft 1.21.1 / NeoForge) ==========

FLOWER_TYPE = "small"  # small — одноблочные цветы; tall — высокие цветы
POTTED = True          # Регистрация горшков для одноблочных цветов

DO_BLOCKS = True       # Создать blocks.txt: блоки, горшки и строки addPlant
DO_ITEMS = True        # Создать items.txt: предметы цветов
DO_CREATIVE = True     # Создать creative.txt: добавление в меню креатива

DO_CUSTOM_TEMPLATE = False  # Дополнительно создать result.txt по старому template.txt

# Исключения: эти цветы не получают регистрацию горшка.
NO_POTTED_FLOWERS = {"heart_flower", "abyss_s_sprout"}

# Все входные и выходные файлы находятся рядом с generate.py.
BASE_DIR = Path(__file__).resolve().parent


def read_names(path):
    """Один ID на строку; пустые строки, комментарии и повторы игнорируются."""
    names = []
    seen = set()
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        name = line.strip()
        if not name or name.startswith("#"):
            continue
        # ID используется одновременно как Minecraft ID и Java-константа.
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", name) or name == "_":
            raise ValueError(f"Строка {number} в list.txt: неверный ID {name!r}. Используй латинские строчные буквы, цифры и подчёркивания; не начинай с цифры.")
        if name not in seen:
            seen.add(name)
            names.append(name)
    if not names:
        raise ValueError("list.txt пуст: добавь хотя бы один ID цветка.")
    return names


def render(template, name):
    return template.replace("{NAME}", name).replace("{NAME_UPPER}", name.upper()).rstrip()


def generate(base_dir, flower_type="small", potted=True, do_blocks=True,
             do_items=True, do_creative=True, do_custom_template=False,
             no_potted_flowers=("heart_flower", "abyss_s_sprout")):
    """Формирует только текстовые фрагменты. Java-файлы проекта не изменяются."""
    base_dir = Path(base_dir).resolve()
    if flower_type not in ("small", "tall"):
        raise ValueError('FLOWER_TYPE должен быть "small" или "tall".')
    names = read_names(base_dir / "list.txt")
    pots = {name for name in names if flower_type == "small" and potted and name not in no_potted_flowers}
    # Не допускаем совпадение ID обычного блока с создаваемым ID горшка.
    if do_blocks:
        collision = {f"potted_{name}" for name in pots} & set(names)
        if collision:
            raise ValueError("Конфликт ID блоков и горшков: " + ", ".join(sorted(collision)))

    def load_template(filename):
        return (base_dir / "templates" / filename).read_text(encoding="utf-8-sig")

    output = {}
    if do_blocks:
        block_template = load_template(f"{flower_type}_block.txt")
        potted_template = load_template("potted_block.txt") if pots else ""
        registration_template = load_template("pot_registration.txt") if pots else ""
        blocks = []
        registrations = []
        for name in names:
            # Горшок всегда сразу под своим цветком.
            blocks.append(render(block_template, name))
            if name in pots:
                blocks.append(render(potted_template, name))
                registrations.append(render(registration_template, name))
        text = "// Вставить объявления в класс ModBlocks, вне методов.\n\n" + "\n\n".join(blocks)
        if registrations:
            text += "\n\n// Отдельно вставить строки ниже в event.enqueueWork, после объявления pot.\n\n"
            text += "\n".join(registrations)
        output["blocks.txt"] = text + "\n"

    if do_items:
        template = load_template("item.txt")
        output["items.txt"] = "\n\n".join(render(template, name) for name in names) + "\n"

    if do_creative:
        template = load_template("creative.txt")
        output["creative.txt"] = "\n".join(render(template, name) for name in names) + "\n"

    if do_custom_template:
        template = (base_dir / "template.txt").read_text(encoding="utf-8-sig")
        output["result.txt"] = "\n\n".join(render(template, name) for name in names) + "\n"

    # Сначала готовим и проверяем весь текст, затем записываем только .txt.
    if not output:
        print("Ни один генератор не включён.")
        return output
    out_dir = base_dir / "output"
    # Не следуем за перенаправлением папки/файлов: скрипт пишет только в свою папку.
    if out_dir.is_symlink() or any((out_dir / name).is_symlink() for name in output):
        raise ValueError("Папка output или выходной файл является символической ссылкой.")
    if out_dir.resolve().parent != base_dir:
        raise ValueError("Папка output должна находиться внутри папки генератора.")
    out_dir.mkdir(exist_ok=True)
    for filename, text in output.items():
        (out_dir / filename).write_text(text, encoding="utf-8")
        print(f"[Готово] output/{filename}")
    print(f"Цветов: {len(names)}. Горшков в blocks.txt: {len(pots) if do_blocks else 0}.")
    return output


def main():
    try:
        generate(BASE_DIR, FLOWER_TYPE, POTTED, DO_BLOCKS, DO_ITEMS, DO_CREATIVE,
                 DO_CUSTOM_TEMPLATE, NO_POTTED_FLOWERS)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
