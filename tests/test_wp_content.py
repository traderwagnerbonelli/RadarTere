import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"collector"))
from wp_content import PlainText
class PlainTextTest(unittest.TestCase):
    def test_text_and_entities(self):
        p=PlainText()
        p.feed("<p>Água &amp; saúde</p><script>ignore</script><p>Outro</p>")
        self.assertEqual(p.text(),"Água & saúde\nOutro")
