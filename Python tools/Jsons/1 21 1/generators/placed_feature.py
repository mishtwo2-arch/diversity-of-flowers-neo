from generators.resource_io import resource_path, queue_json


def generate_placed_feature(name, modid):
    file_path = resource_path(f"data/{modid}/worldgen/placed_feature/{name}.json")

    data = {
        "feature": f"{modid}:{name}",
        "placement": [
            {
                "type": "minecraft:rarity_filter",
                "chance": 1
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:heightmap",
                "heightmap": "WORLD_SURFACE_WG"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    }


    queue_json(file_path, data)
