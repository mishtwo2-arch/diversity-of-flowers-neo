from generators.resource_io import resource_path, queue_json


def generate_tall_block_model_bottom(name, modid):
    file_path = resource_path(f"assets/{modid}/models/block/{name}_bottom.json")

    data =  {
        "parent": "minecraft:block/cross",
        "textures": {
            "cross": f"{modid}:block/{name}_bottom"
        },
        "render_type": "cutout"
    }


    queue_json(file_path, data)
