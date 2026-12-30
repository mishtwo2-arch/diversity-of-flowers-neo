from generators.resource_io import resource_path, queue_json


def generate_blockstates(name, modid):
    file_path = resource_path(f"assets/{modid}/blockstates/{name}.json")

    data = {
        "variants": {
            "": {
                "model": f"{modid}:block/{name}"
            }
        }
    }


    queue_json(file_path, data)
