from generators.resource_io import resource_path, queue_json

def generate_biome_modifier(name, modid):
    file_path = resource_path(f"data/{modid}/neoforge/biome_modifier/{name}.json")

    data = {
        "type": "neoforge:add_features",
        "biomes": [
            "minecraft:plains"
        ],
        "features": [
            f"{modid}:{name}"
        ],
        "step": "vegetal_decoration"
    }


    queue_json(file_path, data)
