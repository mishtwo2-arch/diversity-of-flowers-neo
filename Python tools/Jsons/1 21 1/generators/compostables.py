from generators.resource_io import resource_path, read_json, queue_json


def generate_compostable(name, modid, chance=0.65, update_existing=False):
    if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not 0 <= chance <= 1:
        raise ValueError('COMPOST_CHANCE must be a number from 0 to 1.')
    path = resource_path('data/neoforge/data_maps/item/compostables.json')
    data = read_json(path, {'replace': False, 'values': {}})
    if not isinstance(data, dict) or not isinstance(data.get('values'), dict):
        raise ValueError(f'Invalid NeoForge compostables data map: {path}')
    key = f'{modid}:{name}'
    if key in data['values'] and not update_existing:
        return
    previous = data['values'].get(key, {})
    value = dict(previous) if isinstance(previous, dict) else {}
    value['chance'] = chance
    data['values'][key] = value
    queue_json(path, data, merge=True)
