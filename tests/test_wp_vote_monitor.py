import unittest
from collector.wp_vote_monitor import scan,source_ok

class VoteMonitorTests(unittest.TestCase):
    def test_signals_not_counts(self):
        self.assertEqual(scan("<p>19 votos favoráveis e um voto contrário.</p>"),["voto_contrario","voto_favoravel"])
        self.assertEqual(scan("<p>Foi aprovado por unanimidade.</p>"),[])
        self.assertEqual(scan("<script>voto contrário</script><p>Abstenção.</p>"),["abstencao"])
    def test_source(self):
        self.assertTrue(source_ok("https://camarateresopolis.com.br/noticia/"))
        self.assertFalse(source_ok("https://camarateresopolis.com.br.example.com/noticia"))
        self.assertFalse(source_ok("http://camarateresopolis.com.br/noticia"))
