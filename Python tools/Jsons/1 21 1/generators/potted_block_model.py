from generators.resource_io import resource_path, queue_json


def generate_potted_block_model(name, modid):
    file_path = resource_path(f"assets/{modid}/models/block/potted_{name}.json")

    data = {
        "parent": "minecraft:block/flower_pot_cross",
        "textures": {
            "cross": f"{modid}:block/{name}",
            "plant": f"{modid}:block/{name}"
        },
        "render_type": "cutout"
    }


    queue_json(file_path, data)
