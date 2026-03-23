"""
Leitura de bookmarks do PDF e classificação dos documentos.
"""

import re
from dataclasses import dataclass

from pypdf import PdfReader

from rules import classificar


@dataclass
class Documento:
    """Representa um documento dentro do PDF do PJe."""
    indice: int
    titulo: str
    pagina_inicio: int  # 0-indexed
    pagina_fim: int     # 0-indexed, inclusive
    classificacao: str  # "MANTER" ou "DESCARTAR"

    @property
    def num_paginas(self) -> int:
        return self.pagina_fim - self.pagina_inicio + 1


def _eh_bookmark_pje(titulo: str) -> bool:
    """Verifica se o título segue o padrão de bookmark do PJe."""
    return bool(re.match(r"^\d+\.\s*\d{2}/\d{2}/\d{4}\s*-\s*", titulo.strip()))


def _extrair_pagina(dest, reader: PdfReader) -> int:
    """Extrai o número da página (0-indexed) de um destino de bookmark."""
    if hasattr(dest, "page") and dest.page is not None:
        # Tenta localizar a página no reader
        for i, page in enumerate(reader.pages):
            if page.indirect_reference == dest.page:
                return i
        # Fallback: tenta como IndirectObject
        try:
            page_obj = dest.page.get_object()
            for i, p in enumerate(reader.pages):
                if p.get_object() == page_obj:
                    return i
        except Exception:
            pass
    return 0


def _coletar_bookmarks_flat(outline, reader: PdfReader) -> list[tuple[str, int]]:
    """Coleta todos os bookmarks de forma plana (sem hierarquia), retornando (título, página)."""
    resultado = []
    for item in outline:
        if isinstance(item, list):
            resultado.extend(_coletar_bookmarks_flat(item, reader))
        else:
            try:
                titulo = item.title if hasattr(item, "title") else str(item.get("/Title", ""))
                pagina = _extrair_pagina(item, reader)
                resultado.append((titulo, pagina))
            except Exception:
                continue
    return resultado


def extrair_documentos(caminho_pdf: str) -> list[Documento]:
    """
    Lê o PDF, extrai bookmarks do PJe e retorna lista de Documentos classificados.
    Raises ValueError se o PDF não tiver bookmarks.
    """
    reader = PdfReader(caminho_pdf)
    total_paginas = len(reader.pages)

    outline = reader.outline
    if not outline:
        raise ValueError("Este PDF não possui índice (bookmarks) do PJe e não pode ser processado.")

    bookmarks = _coletar_bookmarks_flat(outline, reader)
    if not bookmarks:
        raise ValueError("Este PDF não possui índice (bookmarks) do PJe e não pode ser processado.")

    # Filtrar apenas bookmarks no padrão PJe
    bookmarks_pje = [(t, p) for t, p in bookmarks if _eh_bookmark_pje(t)]
    if not bookmarks_pje:
        raise ValueError("Nenhum bookmark no formato PJe foi encontrado neste PDF.")

    # Ignorar primeiro (capa) e último (sumário) se houver mais de 2
    if len(bookmarks_pje) > 2:
        bookmarks_pje = bookmarks_pje[1:-1]
    elif len(bookmarks_pje) == 2:
        bookmarks_pje = bookmarks_pje[1:]  # Só ignora a capa

    documentos = []
    for i, (titulo, pag_inicio) in enumerate(bookmarks_pje):
        if i + 1 < len(bookmarks_pje):
            pag_fim = bookmarks_pje[i + 1][1] - 1
        else:
            pag_fim = total_paginas - 1

        # Garantir que pag_fim >= pag_inicio
        if pag_fim < pag_inicio:
            pag_fim = pag_inicio

        classificacao = classificar(titulo)
        doc = Documento(
            indice=i,
            titulo=titulo,
            pagina_inicio=pag_inicio,
            pagina_fim=pag_fim,
            classificacao=classificacao,
        )
        documentos.append(doc)

    return documentos


def obter_total_paginas(caminho_pdf: str) -> int:
    """Retorna o total de páginas do PDF."""
    reader = PdfReader(caminho_pdf)
    return len(reader.pages)
