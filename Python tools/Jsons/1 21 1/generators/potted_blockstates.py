from generators.resource_io import resource_path, queue_json


def generate_potted_blockstates(name, modid):
    file_path = resource_path(f"assets/{modid}/blockstates/potted_{name}.json")

    data = {
        "variants": {
            "": { "model": f"{modid}:block/potted_{name}" }
        }
    }


    queue_json(file_path, data)
