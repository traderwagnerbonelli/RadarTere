import unittest
from collector.doe_index import parse_index, allowed

SOURCE = "https://camarateresopolis.com.br/diario-oficial-2026/"
def link(edition=75, kind="Regular", href="/wp-content/uploads/2026/11/a.pdf", date="24 DE NOVEMBRO DE 2026"):
    return f'<a href="{href}"><b>DOE - Edição {edition} Ano 9 - {kind}</b> | {date}</a>'

class DOEIndexTest(unittest.TestCase):
    def test_same_edition_regular_and_extraordinary(self):
        result = parse_index(link() + link(kind="Extraordinário", href="/b.pdf"), SOURCE, 2026)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["date"], "2026-11-24")
    def test_duplicate_exact(self):
        self.assertEqual(len(parse_index(link() * 2, SOURCE, 2026)), 1)
    def test_conflicting_links(self):
        with self.assertRaises(ValueError):
            parse_index(link() + link(href="/different.pdf"), SOURCE, 2026)
    def test_unrecognized_title(self):
        with self.assertRaises(ValueError):
            parse_index(link() + '<a href="/b.pdf">DOE - Edição desconhecida</a>', SOURCE, 2026)
    def test_wrong_year(self):
        with self.assertRaises(ValueError):
            parse_index(link(date="24 DE NOVEMBRO DE 2025"), SOURCE, 2026)
    def test_external_link(self):
        with self.assertRaises(ValueError):
            parse_index(link(href="https://example.org/a.pdf"), SOURCE, 2026)
    def test_no_editions(self):
        with self.assertRaises(ValueError):
            parse_index("<h1>Erro</h1>", SOURCE, 2026)
    def test_domain(self):
        self.assertFalse(allowed("https://camarateresopolis.com.br.example.org/a.pdf"))
        self.assertFalse(allowed("http://camarateresopolis.com.br/a.pdf"))
        self.assertTrue(allowed(SOURCE))
