import unittest
from collector.geo_reference import parse_csv,reconcile,official
class GeoReferenceTest(unittest.TestCase):
    def test_exact_labels_only(self):
        p,n=parse_csv("Logradouro;Bairro;CEP\nRua X;Várzea;123\nRua Y;Alto;456\n".encode())
        self.assertEqual(p["rows"],2)
        r=reconcile(["Varzea","Alto e Várzea","Alta"],n)
        self.assertEqual([x["status"] for x in r],["exact_normalized","not_matched","not_matched"])
    def test_ambiguous(self):
        self.assertEqual(reconcile(["Varzea"],{"Varzea","Várzea"})[0]["status"],"ambiguous_normalized")
    def test_missing_bairro(self):
        p,n=parse_csv(b"Rua;CEP\nX;123\n")
        self.assertIsNone(p["bairro_column"])
        self.assertFalse(n)
    def test_inverted_cep_columns(self):
        p,n=parse_csv("LOGRADOURO,BAIRRO,CEP,LOCALIDADE\nRua X,Alto,Teresópolis/RJ,25957-182\n".encode())
        self.assertTrue(p["cep_localidade_inconsistency"])
        self.assertEqual(n,{"Alto"})
    def test_external_url(self):
        self.assertFalse(official("https://dados.teresopolis.rj.gov.br.example.org/x"))
