from generators.resource_io import resource_path, queue_json


def generate_tall_item_model(name, modid):
    file_path = resource_path(f"assets/{modid}/models/item/{name}.json")

    data = {
        "parent": f"{modid}:block/{name}_bottom",
        "gui_light": "front"
    }

    queue_json(file_path, data)
