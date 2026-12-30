import contextlib
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate import generate, BASE_DIR


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(BASE_DIR / 'templates', self.root / 'templates')
        shutil.copy2(BASE_DIR / 'template.txt', self.root / 'template.txt')

    def run_generator(self, text, **kwargs):
        (self.root / 'list.txt').write_text(text, encoding='utf-8-sig')
        with contextlib.redirect_stdout(io.StringIO()):
            return generate(self.root, **kwargs)

    def test_normal_pots_items_creative_and_repeats(self):
        result = self.run_generator('red_rose\n\n# test\nred_rose\n blue_rose \n')
        self.assertEqual(set(result), {'blocks.txt', 'items.txt', 'creative.txt'})
        blocks = result['blocks.txt']; self.assertEqual(blocks.count('BLOCKS.register("red_rose"'), 1)
        self.assertIn('BLOCKS.register("potted_red_rose", () -> createPotted(RED_ROSE));', blocks)
        self.assertIn('pot.addPlant(RED_ROSE.getId(), POTTED_RED_ROSE);', blocks)
        self.assertLess(blocks.index('POTTED_RED_ROSE ='), blocks.index('BLUE_ROSE ='))
        self.assertIn('ITEMS.register("red_rose",', result['items.txt'])
        self.assertIn('output.accept(ModItems.RED_ROSE_ITEM);', result['creative.txt'])
        self.assertEqual(result, self.run_generator('red_rose\nblue_rose\n'))
        self.assertFalse(any(self.root.rglob('*.java')))
        self.assertEqual({p.name for p in (self.root/'output').iterdir()}, set(result))

    def test_tall(self):
        result = self.run_generator('tall_rose', flower_type='tall', potted=True)
        self.assertIn('ModBlocks::createTallFlower', result['blocks.txt'])
        self.assertNotIn('POTTED_', result['blocks.txt'])
        self.assertNotIn('addPlant', result['blocks.txt'])

    def test_exceptions_and_pot_switch(self):
        result = self.run_generator('heart_flower\nabyss_s_sprout\nblue_rose')
        self.assertNotIn('POTTED_HEART_FLOWER', result['blocks.txt'])
        self.assertNotIn('POTTED_ABYSS_S_SPROUT', result['blocks.txt'])
        self.assertIn('POTTED_BLUE_ROSE', result['blocks.txt'])
        self.assertNotIn('POTTED_', self.run_generator('blue_rose', potted=False)['blocks.txt'])

    def test_custom_and_individual_switches(self):
        result = self.run_generator('blue_rose', do_blocks=False, do_items=False, do_creative=False, do_custom_template=True)
        self.assertEqual(set(result), {'result.txt'})
        self.assertIn('RegistryObject<Block> BLUE_ROSE', result['result.txt'])
        self.assertEqual(set(self.run_generator('blue_rose', do_blocks=False, do_items=False)), {'creative.txt'})

    def test_invalid_inputs_before_output(self):
        for names in ('1rose', 'a-b', '../rose', '_', 'цветок', 'rose\npotted_rose'):
            with self.assertRaises(ValueError):
                self.run_generator(names)
        self.assertFalse((self.root/'output').exists())
        with self.assertRaises(ValueError):
            self.run_generator('rose', flower_type='wrong')


if __name__ == '__main__':
    unittest.main()
