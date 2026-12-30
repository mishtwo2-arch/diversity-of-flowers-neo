import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run
from generators import resource_io

NS = 'diversity_of_flowers_neo'


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'project'
        self.resources = self.root / 'src/main/resources'
        self.tool = self.root / 'Python tools/Jsons/1 21 1'
        self.tool.mkdir(parents=True)
        (self.root / 'build.gradle').write_text('')
        self.addCleanup(patch.stopall)
        patch.object(resource_io, 'TOOL_DIR', self.tool).start()

    def generate(self, flowers, **options):
        settings = {k: False for k in vars(run) if k.startswith('DO_')}
        settings.update(dict(flowers=flowers, RESOURCES_DIR=self.resources, DRY_RUN=False,
                             OVERWRITE_EXISTING=False, COMPOST_CHANCE=0.65,
                             UPDATE_EXISTING_COMPOST_CHANCE=False, RECIPE_RESULT=None))
        settings.update(options)
        with patch.multiple(run, **settings), contextlib.redirect_stdout(io.StringIO()):
            run.main()

    def json(self, relative):
        return json.loads((self.resources / relative).read_text(encoding='utf-8'))

    def put(self, relative, data):
        file = self.resources / relative
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(data), encoding='utf-8')
        return file

    def snapshot(self):
        return {p.relative_to(self.resources).as_posix():p.read_bytes() for p in self.resources.rglob('*.json')}

    def test_batch_and_idempotence(self):
        opts = dict(DO_ITEM_MODEL=True, DO_BLOCK_MODEL=True, DO_BLOCKSTATES=True,
                    DO_LOOT_TABLE=True, DO_POTTED_ALL=True, DO_SMALL_FLOWER_TAGS=True,
                    DO_COMPOSTABLE=True)
        names = ['new_flower', 'new_flower', 'second_flower', 'heart_flower', 'abyss_s_sprout']
        self.generate(names, **opts)
        loot = self.json(f'data/{NS}/loot_table/blocks/potted_new_flower.json')
        self.assertEqual([[p['entries'][0]['name'], p['rolls']] for p in loot['pools']],
                         [['minecraft:flower_pot', 1], [f'{NS}:new_flower', 1]])
        self.assertEqual(self.json(f'assets/{NS}/blockstates/potted_new_flower.json')['variants']['']['model'], f'{NS}:block/potted_new_flower')
        self.assertEqual(self.json(f'assets/{NS}/models/block/potted_new_flower.json')['textures']['plant'], f'{NS}:block/new_flower')
        self.assertFalse((self.resources / f'assets/{NS}/models/item/potted_new_flower.json').exists())
        for kind in ('block','item'):
            entries = self.json(f'data/{NS}/tags/{kind}/small_flowers.json')['values']
            self.assertEqual(len(entries), 4)
            self.assertEqual(set(entries), {f'{NS}:{n}' for n in names})
            self.assertIn(f'#{NS}:small_flowers', self.json(f'data/minecraft/tags/{kind}/small_flowers.json')['values'])
            self.assertIn(f'#{NS}:flowers', self.json(f'data/c/tags/{kind}/flowers.json')['values'])
        self.assertEqual(set(self.json('data/minecraft/tags/block/flower_pots.json')['values']),
                         {f'{NS}:potted_new_flower', f'{NS}:potted_second_flower'})
        self.assertFalse((self.resources / f'data/{NS}/loot_table/blocks/potted_heart_flower.json').exists())
        self.assertEqual(self.json('data/neoforge/data_maps/item/compostables.json')['values'][f'{NS}:new_flower']['chance'], 0.65)
        before = self.snapshot()
        self.generate(names, **opts)
        self.assertEqual(before, self.snapshot())
        self.assertFalse((self.tool / 'backups').exists())

    def test_existing_tags_compost_and_backups(self):
        tag = f'data/{NS}/tags/block/small_flowers.json'
        original = self.put(tag, {'replace': False, 'values':[{'id': 'example:old', 'required':False}, f'{NS}:previous']})
        compost = 'data/neoforge/data_maps/item/compostables.json'
        prior = self.put(compost, {'replace':False,'values':{f'{NS}:new_flower':{'chance':0.31}, 'example:old':{'chance':0.2}}})
        prior_bytes = prior.read_bytes(); tag_bytes = original.read_bytes()
        self.generate(['new_flower'], DO_SMALL_FLOWER_TAGS=True, DO_COMPOSTABLE=True)
        self.assertEqual(self.json(tag)['values'], [{'id':'example:old','required':False},f'{NS}:previous',f'{NS}:new_flower'])
        self.assertEqual(prior.read_bytes(), prior_bytes)
        backup_files = list((self.tool/'backups').rglob('small_flowers.json'))
        self.assertEqual(len(backup_files),1); self.assertEqual(backup_files[0].read_bytes(),tag_bytes)
        self.generate(['new_flower'], DO_COMPOSTABLE=True, COMPOST_CHANCE=0.8, UPDATE_EXISTING_COMPOST_CHANCE=True)
        self.assertEqual(self.json(compost)['values'][f'{NS}:new_flower']['chance'],0.8)
        self.assertEqual(self.json(compost)['values']['example:old']['chance'],0.2)

    def test_tall_and_excluded_pots(self):
        self.generate(['tall_new'], DO_TALL_FLOWER_TAGS=True, DO_TALL_BLOCKSTATES=True,
                      DO_TALL_BLOCK_MODEL_TOP=True, DO_TALL_BLOCK_MODEL_BOTTOM=True,
                      DO_TALL_ITEM_MODEL=True, DO_TALL_LOOT_TABLE=True, DO_POTTED_ALL=True)
        self.assertEqual(self.json(f'data/{NS}/tags/block/tall_flowers.json')['values'], [f'{NS}:tall_new'])
        self.assertFalse((self.resources/f'data/{NS}/loot_table/blocks/potted_tall_new.json').exists())
        self.generate(['tall_new'], DO_POTTED_ALL=True)
        self.assertFalse((self.resources/f'data/{NS}/loot_table/blocks/potted_tall_new.json').exists())
        with self.assertRaises(ValueError):
            self.generate(['tall_new'], DO_SMALL_FLOWER_TAGS=True)
        with self.assertRaises(ValueError):
            self.generate(['x'], DO_BLOCKSTATES=True, DO_TALL_BLOCKSTATES=True)

    def test_original_worldgen_recipe_and_optional_potted_item(self):
        self.generate(['x'], DO_BIOME_MODIFIER=True, DO_CONFIGURED_FEATURE=True, DO_PLACED_FEATURE=True,
                      DO_RECIPE=True, RECIPE_RESULT='minecraft:red_dye', DO_POTTED_ITEM_MODEL=True,
                      RESOURCES_DIR=None)
        self.assertEqual(self.json(f'data/{NS}/recipe/x.json')['result']['id'],'minecraft:red_dye')
        self.assertEqual(self.json(f'data/{NS}/worldgen/placed_feature/x.json')['feature'],f'{NS}:x')
        self.assertEqual(self.json(f'data/{NS}/neoforge/biome_modifier/x.json')['features'],[f'{NS}:x'])
        self.assertEqual(self.json(f'assets/{NS}/models/item/potted_x.json')['parent'],f'{NS}:block/potted_x')
        with self.assertRaises(ValueError):
            self.generate(['y'], DO_RECIPE=True, DO_ITEM_MODEL=True)
        self.assertFalse((self.resources/f'assets/{NS}/models/item/y.json').exists())

    def test_dry_run_and_overwrite(self):
        self.generate(['x'], DO_POTTED_ALL=True, DRY_RUN=True)
        self.assertFalse(self.resources.exists())
        path = f'assets/{NS}/models/block/x.json'
        self.put(path, {'custom': True})
        self.generate(['x'], DO_BLOCK_MODEL=True)
        self.assertEqual(self.json(path), {'custom':True})
        self.generate(['x'], DO_BLOCK_MODEL=True, OVERWRITE_EXISTING=True)
        self.assertIn('textures', self.json(path))
        self.assertEqual(len(list((self.tool/'backups').rglob('x.json'))),1)

    def test_malformed_tag_stops_before_writing(self):
        p=self.resources/f'data/{NS}/tags/item/small_flowers.json'; p.parent.mkdir(parents=True); p.write_text('{broken')
        before=self.snapshot()
        with self.assertRaises(ValueError):
            self.generate(['x'], DO_BLOCK_MODEL=True, DO_SMALL_FLOWER_TAGS=True, DO_POTTED_ALL=True)
        self.assertEqual(self.snapshot(),before)
        with self.assertRaises(ValueError):
            self.generate(['../outside'], DO_BLOCK_MODEL=True)


if __name__ == '__main__':
    unittest.main()
