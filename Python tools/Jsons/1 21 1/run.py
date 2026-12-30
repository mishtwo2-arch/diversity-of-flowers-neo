from generators.item_model import generate_item_model
from generators.potted_item_model import generate_potted_item_model
from generators.block_model import generate_block_model
from generators.potted_block_model import generate_potted_block_model
from generators.blockstates import generate_blockstates
from generators.potted_blockstates import generate_potted_blockstates
from generators.tall_blockstates import generate_tall_blockstates
from generators.tall_block_model_top import generate_tall_block_model_top
from generators.tall_block_model_bottom import generate_tall_block_model_bottom
from generators.tall_item_model import generate_tall_item_model
from generators.loot_table import generate_loot_table
from generators.tall_loot_table import generate_tall_loot_table
from generators.biome_modifier import generate_biome_modifier
from generators.configured_feature import generate_configured_feature
from generators.placed_feature import generate_placed_feature
from generators.recipe import generate_recipe
from generators.potted_loot_table import generate_potted_loot_table
from generators.flower_tags import generate_flower_tags, generate_potted_tag
from generators.compostables import generate_compostable
from generators.resource_io import configure, finish, validate_id, validate_resource_location, resource_path, read_json


# Minecraft 1.21.1 / NeoForge
MODID = "diversity_of_flowers_neo"

flowers = [
    "common_kelm"
]

# Путь к папке ресурсов проекта. None — определить автоматически.
RESOURCES_DIR = None

# Предпросмотр изменений без создания и изменения файлов.
DRY_RUN = False

# Разрешить перезапись существующих файлов ресурсов.
OVERWRITE_EXISTING = False


# ========== ОБЫЧНЫЕ ЦВЕТЫ ==========

DO_ITEM_MODEL = False          # Модель предмета цветка
DO_BLOCK_MODEL = False         # Модель блока цветка
DO_BLOCKSTATES = False         # Состояния блока цветка
DO_LOOT_TABLE = False          # Выпадение цветка при разрушении


# ========== ВЫСОКИЕ ЦВЕТЫ ==========

DO_TALL_BLOCK_MODEL_TOP = False     # Модель верхней части цветка
DO_TALL_BLOCK_MODEL_BOTTOM = False  # Модель нижней части цветка
DO_TALL_ITEM_MODEL = False          # Модель предмета высокого цветка
DO_TALL_BLOCKSTATES = False         # Состояния блока высокого цветка
DO_TALL_LOOT_TABLE = False          # Выпадение высокого цветка


# ========== ЦВЕТОЧНЫЕ ГОРШКИ ==========

DO_POTTED_ITEM_MODEL = False    # Модель предмета заполненного горшка
DO_POTTED_BLOCK_MODEL = False   # Модель блока заполненного горшка
DO_POTTED_BLOCKSTATES = False   # Состояния блока заполненного горшка
DO_POTTED_LOOT_TABLE = False    # Выпадение горшка и цветка при разрушении
DO_POTTED_TAG = False           # Добавление блока в тег цветочных горшков
DO_POTTED_ALL = False           # Создание всех необходимых ресурсов горшка

# Цветы, для которых не создаются горшки.
NO_POTTED_FLOWERS = {"heart_flower", "abyss_s_sprout"}


# ========== ГЕНЕРАЦИЯ В МИРЕ ==========

DO_BIOME_MODIFIER = True       # Добавление цветка в определённые биомы
DO_CONFIGURED_FEATURE = True   # Настройки размера и плотности группы цветов
DO_PLACED_FEATURE = True       # Настройки частоты и условий появления цветов


# ========== ТЕГИ ==========

DO_SMALL_FLOWER_TAGS = False    # Добавление одноблочного цветка в теги
DO_TALL_FLOWER_TAGS = False      # Добавление высокого цветка в теги


# ========== КРАФТ ==========

DO_RECIPE = False               # Создание рецепта крафта из цветка
RECIPE_RESULT = None            # ID получаемого предмета, например minecraft:red_dye


# ========== КОМПОСТИРОВАНИЕ ==========

DO_COMPOSTABLE = True                   # Добавление цветка в компостируемые предметы
COMPOST_CHANCE = 0.65                    # Вероятность повышения уровня компостера (65%)
UPDATE_EXISTING_COMPOST_CHANCE = False   # Разрешить изменение существующего шанса

NO_POTTED_FLOWERS = {"heart_flower", "abyss_s_sprout"}


def main():
    enabled = any(value for key, value in globals().items() if key.startswith("DO_"))
    if not enabled:
        print("DONE: no generators enabled (set the required DO_ flags to True).")
        return
    validate_id(MODID, "mod ID")
    if MODID in {"minecraft", "c", "neoforge"}:
        raise ValueError("Set MODID to your own mod namespace.")
    if not isinstance(flowers, (list, tuple)) or not flowers:
        raise ValueError("flowers must be a non-empty list of flower IDs.")
    names = list(dict.fromkeys(validate_id(flower, "flower ID") for flower in flowers))
    normal = any((DO_ITEM_MODEL, DO_BLOCK_MODEL, DO_BLOCKSTATES, DO_LOOT_TABLE, DO_SMALL_FLOWER_TAGS))
    tall = any((DO_TALL_BLOCK_MODEL_TOP, DO_TALL_BLOCK_MODEL_BOTTOM, DO_TALL_ITEM_MODEL,
                DO_TALL_BLOCKSTATES, DO_TALL_LOOT_TABLE, DO_TALL_FLOWER_TAGS))
    if normal and tall:
        raise ValueError("Small and tall flower generators cannot run in the same batch. Run them separately.")
    if DO_RECIPE:
        validate_resource_location(RECIPE_RESULT)
    if DO_COMPOSTABLE and (isinstance(COMPOST_CHANCE, bool) or not isinstance(COMPOST_CHANCE, (int, float)) or not 0 <= COMPOST_CHANCE <= 1):
        raise ValueError("COMPOST_CHANCE must be a number from 0 to 1.")
    configure(RESOURCES_DIR, overwrite=OVERWRITE_EXISTING, dry_run=DRY_RUN)
    pot_enabled = any((DO_POTTED_ITEM_MODEL, DO_POTTED_BLOCK_MODEL, DO_POTTED_BLOCKSTATES,
                       DO_POTTED_LOOT_TABLE, DO_POTTED_TAG, DO_POTTED_ALL))

    for flower in names:
        if DO_ITEM_MODEL:
            generate_item_model(flower, MODID)
        if DO_BLOCK_MODEL:
            generate_block_model(flower, MODID)
        if DO_BLOCKSTATES:
            generate_blockstates(flower, MODID)
        if DO_TALL_BLOCK_MODEL_TOP:
            generate_tall_block_model_top(flower, MODID)
        if DO_TALL_BLOCK_MODEL_BOTTOM:
            generate_tall_block_model_bottom(flower, MODID)
        if DO_TALL_ITEM_MODEL:
            generate_tall_item_model(flower, MODID)
        if DO_TALL_BLOCKSTATES:
            generate_tall_blockstates(flower, MODID)
        if DO_LOOT_TABLE:
            generate_loot_table(flower, MODID)
        if DO_TALL_LOOT_TABLE:
            generate_tall_loot_table(flower, MODID)
        if DO_BIOME_MODIFIER:
            generate_biome_modifier(flower, MODID)
        if DO_CONFIGURED_FEATURE:
            generate_configured_feature(flower, MODID)
        if DO_PLACED_FEATURE:
            generate_placed_feature(flower, MODID)
        if DO_RECIPE:
            generate_recipe(flower, MODID, RECIPE_RESULT)
        if DO_SMALL_FLOWER_TAGS:
            generate_flower_tags(flower, MODID, tall=False)
        if DO_TALL_FLOWER_TAGS:
            generate_flower_tags(flower, MODID, tall=True)
        if DO_COMPOSTABLE:
            generate_compostable(flower, MODID, COMPOST_CHANCE, UPDATE_EXISTING_COMPOST_CHANCE)

        if pot_enabled:
            # Skip tall flowers and the explicit exceptions. Check previously tagged tall flowers too.
            tall_path = resource_path(f"data/{MODID}/tags/block/tall_flowers.json")
            previous = read_json(tall_path, {"values": []})
            if not isinstance(previous, dict) or not isinstance(previous.get("values"), list):
                raise ValueError(f"Invalid tag structure: {tall_path}")
            ident = f"{MODID}:{flower}"
            previously_tall = any(v == ident or isinstance(v, dict) and v.get("id") == ident for v in previous["values"])
            if tall or previously_tall or flower in NO_POTTED_FLOWERS:
                print(f"[SKIP pot] {flower}: tall flower or exception")
                continue
            if DO_POTTED_ITEM_MODEL:
                generate_potted_item_model(flower, MODID)
            if DO_POTTED_BLOCK_MODEL or DO_POTTED_ALL:
                generate_potted_block_model(flower, MODID)
            if DO_POTTED_BLOCKSTATES or DO_POTTED_ALL:
                generate_potted_blockstates(flower, MODID)
            if DO_POTTED_LOOT_TABLE or DO_POTTED_ALL:
                generate_potted_loot_table(flower, MODID)
            if DO_POTTED_TAG or DO_POTTED_ALL:
                generate_potted_tag(flower, MODID)

    finish()


if __name__ == "__main__":
    main()
