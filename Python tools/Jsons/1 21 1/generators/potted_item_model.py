from generators.resource_io import resource_path, queue_json


def generate_potted_item_model(name, modid):
    file_path = resource_path(f"assets/{modid}/models/item/potted_{name}.json")

    data = {
        "parent":  f"{modid}:block/potted_{name}"
    }

    queue_json(file_path, data)
