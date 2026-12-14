import unittest
from collector.profile_probe import Images, allowed

class ProfileProbeTest(unittest.TestCase):
    def test_extract_only_official_uploads(self):
        p = Images("https://camarateresopolis.com.br/vereador/exemplo/")
        p.feed('<img src="/wp-content/uploads/a.jpg" alt="Retrato"><img src="https://other.example/wp-content/uploads/b.jpg"><meta property="og:image" content="/wp-content/uploads/c.jpg">')
        self.assertEqual(len(p.candidates), 2)
        self.assertEqual(p.candidates[0]["alt"], "Retrato")
    def test_host(self):
        self.assertFalse(allowed("https://camarateresopolis.com.br.evil.example/"))
        self.assertFalse(allowed("http://camarateresopolis.com.br/"))
