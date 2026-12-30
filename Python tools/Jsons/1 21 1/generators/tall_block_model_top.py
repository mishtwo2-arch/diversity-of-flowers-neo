from generators.resource_io import resource_path, queue_json


def generate_tall_block_model_top(name, modid):
    file_path = resource_path(f"assets/{modid}/models/block/{name}_top.json")

    data =  {
        "parent": "minecraft:block/cross",
        "textures": {
            "cross": f"{modid}:block/{name}_top"
        },
        "render_type": "cutout"
    }


    queue_json(file_path, data)
