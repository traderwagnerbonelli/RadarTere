import csv,io,unittest
from collector.tse_votes import extract
HEAD="ANO_ELEICAO;SG_UF;NM_MUNICIPIO;DS_CARGO;NR_TURNO;SQ_CANDIDATO;NM_CANDIDATO;NM_URNA_CANDIDATO;NR_ZONA;QT_VOTOS_NOMINAIS;CD_MUNICIPIO\n"
ROW="2024;RJ;TERESÓPOLIS;VEREADOR;1;123456;PESSOA TESTE;TESTE;38;12;59153\n"
IDS=[{"status":"exact_candidate_match","legal_name":"Pessoa Teste","ballot_name":"Teste","profile_url":"https://camarateresopolis.com.br/vereador/teste/"}]
class TSEVotesTest(unittest.TestCase):
    def run_extract(self,raw):return extract(csv.DictReader(io.StringIO(HEAD+raw),delimiter=";"),IDS)
    def test_sum_zones(self):
        a,n=self.run_extract(ROW+ROW.replace(";38;12;",";221;8;"))
        self.assertEqual(a,[{"id":"teste","candidate_id":"123456","votes":20,"zones":[38,221]}])
        self.assertEqual(n,2)
    def test_duplicate(self):
        with self.assertRaises(ValueError):self.run_extract(ROW+ROW)
    def test_wrong_city(self):
        with self.assertRaises(ValueError):self.run_extract(ROW.replace("TERESÓPOLIS","NITEROI"))
    def test_invalid_vote(self):
        with self.assertRaises(ValueError):self.run_extract(ROW.replace(";12;",";-1;"))
    def test_ambiguous(self):
        with self.assertRaises(ValueError):self.run_extract(ROW+ROW.replace("123456","123457"))
