from generators.resource_io import resource_path, queue_json


def generate_recipe(name, modid, result):
    file_path = resource_path(f"data/{modid}/recipe/{name}.json")

    data = {
        "type": "minecraft:crafting_shapeless",
        "ingredients": [
            {
                "item": f"{modid}:{name}"
            }
        ],
        "result": {
            "id": result,
            "count": 1
        }
    }


    queue_json(file_path, data)
