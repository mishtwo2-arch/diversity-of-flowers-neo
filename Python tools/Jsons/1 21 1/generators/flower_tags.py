from generators.resource_io import resource_path, read_json, queue_json


def add_tag_value(namespace, registry, tag, value):
    path = resource_path(f'data/{namespace}/tags/{registry}/{tag}.json')
    data = read_json(path, {'replace': False, 'values': []})
    if not isinstance(data, dict) or not isinstance(data.get('values'), list):
        raise ValueError(f'Invalid tag structure: {path}')
    # Preserve existing entries, unknown fields and replace setting.
    # Both string and optional-object entries are supported.
    for entry in data['values']:
        if isinstance(entry, str) and entry == value:
            return
        if isinstance(entry, dict) and entry.get('id') == value:
            return
    data['values'].append(value)
    queue_json(path, data, merge=True)


def generate_flower_tags(name, modid, tall=False):
    if modid in ('minecraft', 'c', 'neoforge'):
        raise ValueError('Use your own mod namespace for flower tags.')
    family = 'tall_flowers' if tall else 'small_flowers'
    other = 'small_flowers' if tall else 'tall_flowers'
    identifier = f'{modid}:{name}'
    # Avoid putting the same flower into both sizes in the mod's own tags.
    for registry in ('block', 'item'):
        other_path = resource_path(f'data/{modid}/tags/{registry}/{other}.json')
        other_data = read_json(other_path, {'values': []})
        if not isinstance(other_data, dict) or not isinstance(other_data.get('values'), list):
            raise ValueError(f'Invalid tag structure: {other_path}')
        if any((v == identifier if isinstance(v, str) else isinstance(v, dict) and v.get('id') == identifier) for v in other_data['values']):
            raise ValueError(f'{identifier} already belongs to {other_path}. Correct its existing tag manually first.')
        add_tag_value(modid, registry, family, identifier)
        add_tag_value(modid, registry, 'flowers', f'#{modid}:{family}')
        add_tag_value('minecraft', registry, family, f'#{modid}:{family}')
        add_tag_value('minecraft', registry, 'flowers', f'#{modid}:flowers')
        add_tag_value('c', registry, 'flowers', f'#{modid}:flowers')


def generate_potted_tag(name, modid):
    # Potted flowers are blocks, not normal flower items.
    add_tag_value('minecraft', 'block', 'flower_pots', f'{modid}:potted_{name}')
