from generators.resource_io import resource_path, queue_json


def generate_item_model(name, modid):
    file_path = resource_path(f"assets/{modid}/models/item/{name}.json")

    data = {
        "parent": "item/generated",
        "textures": {
            "layer0": f"{modid}:block/{name}"
        }
    }

    queue_json(file_path, data)
