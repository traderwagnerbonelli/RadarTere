import unittest
from collector.wp_proposition_monitor import identifiers,build_report,reviewed_pairs

class PropositionMonitorTests(unittest.TestCase):
    def test_numbers_and_types(self):
        self.assertEqual(identifiers("<p>Projeto de Lei nº 197/25; PL-197/25; PL nº 197/2025; PLC 009/2024; Projeto de Resolução nº 001/2025.</p>"),
                         ["PL-197-2025","PLC-009-2024","PR-001-2025"])
        self.assertEqual(identifiers("Requerimento de Apoio nº 01/2026; Moção nº 12/2026; Indicação 123/2026"),["IND-123-2026","MOC-012-2026","REQ-APOIO-001-2026"])
    def test_hyphenated_reference(self):
        self.assertEqual(identifiers("PL-197/25"),["PL-197-2025"])
    def test_no_invented_number(self):
        self.assertEqual(identifiers("Lei Complementar 351/2025, reunião 20/2026, Projeto de lei nº ___/2025, projeto de lei sobre saúde; PL 12."),
                         [])
        self.assertEqual(identifiers("<script>PL 88/2026</script>"),[])
    def test_reference_dedup(self):
        source="https://camarateresopolis.com.br/exemplo/"
        p=dict(source=source,html="PL 12/2026, PL 012/2026, PL 14/2026",post_id=1,published="2026-01-01",modified="2026-01-01",content_sha256="a",response_sha256="b")
        r=build_report([p],{("PL-012-2026",source)})
        self.assertEqual(r["unique_candidate_ids"],2)
        self.assertEqual(r["unreviewed_ids"],["PL-014-2026"])
        self.assertEqual(r["unreviewed_pairs"],1)
    def test_reviewed_index(self):
        pairs=reviewed_pairs()
        self.assertEqual(len(pairs),23)
        self.assertEqual(len({i for i,_ in pairs}),17)
