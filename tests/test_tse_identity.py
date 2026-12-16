import unittest
import csv
import io
from collector.tse_identity import match_candidates,choose_profiles
HEAD="ANO_ELEICAO;SG_UF;NM_UE;DS_CARGO;NM_CANDIDATO;NM_URNA_CANDIDATO;NR_CPF_CANDIDATO\n"
ROW="2024;RJ;TERESOPOLIS;VEREADOR;PESSOA TESTE DA SILVA;PESSOA TESTE;00000000000\n"
P=[{"name":"Pessoa Teste","profile_url":"https://camarateresopolis.com.br/vereador/teste/"}]
class TSEIdentityTest(unittest.TestCase):
    def run_match(self, raw, profiles=P):
        return match_candidates(csv.DictReader(io.StringIO(HEAD+raw),delimiter=";"),profiles)
    def test_exact_and_privacy(self):
        r=self.run_match(ROW)
        self.assertEqual(r["exact_candidates"],1)
        self.assertNotIn("00000000000",str(r))
        self.assertFalse(r["validated_for_publication"])
    def test_collision(self):
        r=self.run_match(ROW+ROW.replace("DA SILVA","DA COSTA"))
        self.assertEqual(r["records"][0]["status"],"ambiguous")
    def test_no_fuzzy(self):
        r=self.run_match(ROW.replace("PESSOA TESTE;","PESSOA TEST;"))
        self.assertEqual(r["exact_candidates"],0)
    def test_other_city(self):
        with self.assertRaises(ValueError):
            self.run_match(ROW.replace("TERESOPOLIS","NITEROI"))
    def test_alias_from_inauguration(self):
        r=self.run_match(ROW.replace("PESSOA TESTE;","MARCOS RANGEL;"),[{"name":"Rangel","profile_url":"official"}])
        self.assertEqual(r["exact_candidates"],1)
    def test_historical_union(self):
        r=choose_profiles({"records":P},{"records":P+[{"name":"Outra Pessoa","profile_url":"official"}]})
        self.assertEqual(len(r),2)
