"""
Regras de classificação de documentos do PJe.
Determina quais bookmarks devem ser MANTIDOS ou DESCARTADOS.
"""

import re
import unicodedata

# Tipos de documento que devem ser DESCARTADOS (case-insensitive, sem acentos)
DESCARTAR_TIPOS = [
    "contracheque",
    "hollerith",
    "ficha de empregado",
    "controle de frequencia",
    "controle de frequência",
    "acordo coletivo de trabalho",
    "convencao coletiva de trabalho",
    "convenção coletiva de trabalho",
    "dissidio coletivo",
    "dissídio coletivo",
    "procuracao",
    "procuração",
    "substabelecimento",
    "registro geral",
    "carteira de identidade",
    "ctps",
    "cpf",
    "declaracao de hipossuficiencia",
    "declaração de hipossuficiência",
    "aviso de recebimento",
    "notificacao",
    "notificação",
    "intimacao",
    "intimação",
    "comprovante de deposito recursal",
    "comprovante de depósito recursal",
    "comprovante de deposito judicial",
    "comprovante de depósito judicial",
    "replica",
    "réplica",
    "contrarrazoes",
    "contrarrazões",
    "contraminuta",
    "solicitacao de habilitacao",
    "solicitação de habilitação",
    "regulamento interno",
    "ata da audiencia",
    "ata da audiência",
    "manifestacao",
    "manifestação",
    "planilha de calculos",
    "planilha de cálculos",
    "guias de depositos judiciais",
    "guias de depósitos judiciais",
]

# Descrições parciais que indicam DESCARTAR (dentro de "Documento Diverso" ou "Certidão")
DESCARTAR_DESCRICAO_PARCIAL = [
    "custas judiciais",
    "deposito judicial",
    "depósito judicial",
    "ato ordinatorio",
    "ato ordinatório",
    "designacao de audiencia",
    "designação de audiência",
    "recebido",
    "licenca medica",
    "licença médica",
    "ferias",
    "férias",
    "publicacao no dejt",
    "publicação no dejt",
    "remessa",
]

# Tipos que devem ser MANTIDOS (prioridade sobre DESCARTAR)
MANTER_TIPOS = [
    "peticao inicial",
    "petição inicial",
    "sentenca",
    "sentença",
    "acordao",
    "acórdão",
    "decisao",
    "decisão",
    "despacho",
    "recurso ordinario",
    "recurso ordinário",
    "recurso de revista",
    "agravo de instrumento",
    "embargos de declaracao",
    "embargos de declaração",
]

# Exceções dentro dos tipos MANTER
MANTER_EXCECOES = [
    "sentenca com forca de alvara",
    "sentença com força de alvará",
]

# Descrições que forçam MANTER mesmo em tipos genéricos
MANTER_DESCRICAO_PARCIAL = [
    "tst",
    "transito em julgado",
    "trânsito em julgado",
    "inicial",
]


def _normalizar(texto: str) -> str:
    """Remove acentos e converte para minúsculas."""
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c))
    return sem_acento.lower().strip()


def _parse_bookmark(titulo: str) -> tuple[str, str]:
    """
    Extrai tipo e descrição de um bookmark do PJe.
    Formato: '{número}. {data} - {tipo} ({descrição}) - {ID}'
    ou:      '{número}. {data} - {tipo} - {ID}'
    Retorna (tipo, descrição) ambos em minúsculas sem acento.
    """
    # Remove o número e data do início
    # Padrão: "55. 29/04/2017 - Sentença - 2e51f44"
    match = re.match(r"^\d+\.\s*\d{2}/\d{2}/\d{4}\s*-\s*(.+)$", titulo.strip())
    if not match:
        return (_normalizar(titulo), "")

    resto = match.group(1).strip()

    # Remove o ID do final (último " - {alfanumérico curto}")
    resto = re.sub(r"\s*-\s*[a-zA-Z0-9]{6,10}\s*$", "", resto)

    # Extrai tipo e descrição entre parênteses
    match_desc = re.match(r"^(.+?)\s*\((.+)\)\s*$", resto)
    if match_desc:
        tipo = match_desc.group(1).strip()
        descricao = match_desc.group(2).strip()
    else:
        tipo = resto.strip()
        descricao = ""

    return (_normalizar(tipo), _normalizar(descricao))


def classificar(titulo_bookmark: str) -> str:
    """
    Classifica um bookmark como 'MANTER' ou 'DESCARTAR'.
    Retorna a string correspondente.
    """
    tipo, descricao = _parse_bookmark(titulo_bookmark)
    texto_completo = _normalizar(titulo_bookmark)

    # Verificar se é exceção de MANTER (deve descartar)
    for exc in MANTER_EXCECOES:
        if _normalizar(exc) in tipo:
            return "DESCARTAR"

    # Verificar tipos que devem ser MANTIDOS
    for manter in MANTER_TIPOS:
        norm = _normalizar(manter)
        if norm in tipo:
            return "MANTER"

    # Verificar descrições que forçam MANTER
    for desc_manter in MANTER_DESCRICAO_PARCIAL:
        norm = _normalizar(desc_manter)
        if norm in descricao or norm in texto_completo:
            return "MANTER"

    # "Certidão" com descrição de trânsito em julgado -> MANTER (já coberto acima)
    # "Certidão" genérica com descrições de descartar
    if "certidao" in tipo or "certidão" in tipo:
        for desc_desc in DESCARTAR_DESCRICAO_PARCIAL:
            if _normalizar(desc_desc) in descricao:
                return "DESCARTAR"
        # Certidão sem descrição conhecida -> MANTER (regra geral)
        return "MANTER"

    # "Documento Diverso" com descrição TST -> MANTER (já coberto)
    # "Documento Diverso" com descrições de descartar
    if "documento diverso" in tipo:
        for desc_desc in DESCARTAR_DESCRICAO_PARCIAL:
            if _normalizar(desc_desc) in descricao:
                return "DESCARTAR"
        # Documento Diverso sem descrição conhecida de descartar -> MANTER
        return "MANTER"

    # Verificar tipos que devem ser DESCARTADOS
    for descartar in DESCARTAR_TIPOS:
        norm = _normalizar(descartar)
        if norm in tipo:
            return "DESCARTAR"

    # "Petição" genérica sem descrição substantiva -> DESCARTAR
    if "peticao" in tipo or "petição" in tipo or "peticao em pdf" in tipo:
        # Petição Inicial já foi capturada acima
        # Petição genérica ou "Petição em PDF" sem descrição -> DESCARTAR
        if not descricao or len(descricao) < 5:
            return "DESCARTAR"
        # Petição com descrição -> MANTER por segurança
        return "MANTER"

    # Regra geral: na dúvida, MANTER
    return "MANTER"
