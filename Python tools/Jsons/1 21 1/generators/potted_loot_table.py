from generators.resource_io import resource_path, queue_json


def generate_potted_loot_table(name, modid):
    path = resource_path(f'data/{modid}/loot_table/blocks/potted_{name}.json')
    # Separate pools guarantee both items during normal survival-mode breaking.
    data = {
        'type': 'minecraft:block',
        'pools': [
            {
                'rolls': 1,
                'entries': [{'type': 'minecraft:item', 'name': item}],
                'conditions': [{'condition': 'minecraft:survives_explosion'}]
            }
            for item in ('minecraft:flower_pot', f'{modid}:{name}')
        ]
    }
    queue_json(path, data)
