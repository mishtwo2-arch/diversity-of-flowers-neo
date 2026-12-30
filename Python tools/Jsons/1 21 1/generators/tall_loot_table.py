from generators.resource_io import resource_path, queue_json


def generate_tall_loot_table(name, modid):
    file_path = resource_path(f"data/{modid}/loot_table/blocks/{name}.json")

    data = {
        "type": "minecraft:block",
        "pools": [
            {
                "rolls": 1,
                "conditions": [
                    {
                        "condition": "minecraft:block_state_property",
                        "block": f"{modid}:{name}",
                        "properties": {
                            "half": "lower"
                        }
                    }
                ],
                "entries": [
                    {
                        "type": "minecraft:item",
                        "name": f"{modid}:{name}"
                    }
                ]
            }
        ]
    }

    queue_json(file_path, data)
