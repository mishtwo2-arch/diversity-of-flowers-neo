from generators.resource_io import resource_path, queue_json


def generate_loot_table(name, modid):
    file_path = resource_path(f"data/{modid}/loot_table/blocks/{name}.json")

    data = {
        "type": "minecraft:block",
        "pools": [
            {
                "rolls": 1,
                "entries": [
                    {
                        "type": "minecraft:item",
                        "name": f"{modid}:{name}"
                    }
                ],
                "conditions": [
                    {
                        "condition": "minecraft:survives_explosion"
                    }
                ]
            }
        ]
    }

    queue_json(file_path, data)
