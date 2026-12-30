from generators.resource_io import resource_path, queue_json


def generate_block_model(name, modid):
    file_path = resource_path(f"assets/{modid}/models/block/{name}.json")

    data = {
        "parent": "block/cross",
        "textures": {
            "cross": f"{modid}:block/{name}",
            "particle": f"{modid}:block/{name}"
        },
        "render_type": "cutout"
    }


    queue_json(file_path, data)
