from generators.resource_io import resource_path, queue_json


def generate_tall_blockstates(name, modid):
    file_path = resource_path(f"assets/{modid}/blockstates/{name}.json")

    data = {
        "variants": {
            "half=lower": {
                "model": f"{modid}:block/{name}_bottom"
            },
            "half=upper": {
                "model": f"{modid}:block/{name}_top"
            }
        }
    }


    queue_json(file_path, data)
