import unittest
from pathlib import Path

class TestIndonesianTranslation(unittest.TestCase):
    def test_readme_id_exists_and_not_empty(self):
        readme_path = Path('README.id.md')
        self.assertTrue(readme_path.exists(), 'README.id.md should exist')
        content = readme_path.read_text(encoding='utf-8')
        self.assertGreater(len(content), 100, 'README.id.md should have substantive content')

    def test_readme_id_contains_fastify_references(self):
        readme_path = Path('README.id.md')
        content = readme_path.read_text(encoding='utf-8').lower()
        self.assertIn('fastify', content)

if __name__ == '__main__':
    unittest.main()
