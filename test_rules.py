from rules import classificar

tests = [
    ("2. 15/06/2016 - Petição Inicial (INICIAL ANUÊNIO) - 13500ac", "MANTER"),
    ("55. 29/04/2017 - Sentença - 2e51f44", "MANTER"),
    ("70. 30/04/2018 - Acórdão - a0e5097", "MANTER"),
    ("31. 07/07/2016 - Contracheque / Hollerith (EDLA) - 614be2b", "DESCARTAR"),
    ("10. 01/01/2020 - Procuração - abc1234", "DESCARTAR"),
    ("20. 01/01/2020 - Decisão (Admissibilidade RR) - def5678", "MANTER"),
    ("30. 01/01/2020 - Ata da Audiência - ghi9012", "DESCARTAR"),
    ("40. 01/01/2020 - Certidão (Trânsito em Julgado) - jkl3456", "MANTER"),
    ("50. 01/01/2020 - Certidão (Publicação no DEJT) - mno7890", "DESCARTAR"),
    ("60. 01/01/2020 - Documento Diverso (TST) - pqr1234", "MANTER"),
    ("70. 01/01/2020 - Réplica - stu5678", "DESCARTAR"),
    ("80. 01/01/2020 - Contrarrazões - vwx9012", "DESCARTAR"),
    ("90. 01/01/2020 - Despacho - yza3456", "MANTER"),
    ("100. 01/01/2020 - Recurso Ordinário - bcd7890", "MANTER"),
    ("110. 01/01/2020 - Manifestação (Concordância) - efg1234", "DESCARTAR"),
    ("120. 01/01/2020 - Sentença com Força de Alvará - hij5678", "DESCARTAR"),
    ("5. 01/01/2020 - Embargos de Declaração - abc1234", "MANTER"),
    ("6. 01/01/2020 - Recurso de Revista - abc1234", "MANTER"),
    ("7. 01/01/2020 - Agravo de Instrumento em Recurso de Revista - abc1234", "MANTER"),
    ("8. 01/01/2020 - Planilha de Cálculos - abc1234", "DESCARTAR"),
    ("9. 01/01/2020 - Substabelecimento Total - abc1234", "DESCARTAR"),
]

failed = 0
for titulo, esperado in tests:
    resultado = classificar(titulo)
    if resultado != esperado:
        print(f"FAIL: {titulo}")
        print(f"  Esperado: {esperado}, Obtido: {resultado}")
        failed += 1

if failed == 0:
    print(f"All {len(tests)} tests passed!")
else:
    print(f"{failed}/{len(tests)} tests FAILED")
