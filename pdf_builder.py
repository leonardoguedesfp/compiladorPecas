"""
Montagem do PDF filtrado contendo apenas os documentos classificados como MANTER.
"""

from pypdf import PdfReader, PdfWriter

from pdf_parser import Documento


def gerar_pdf_filtrado(
    caminho_origem: str,
    caminho_destino: str,
    documentos: list[Documento],
    callback_progresso=None,
) -> int:
    """
    Gera um PDF contendo apenas os documentos marcados como MANTER.

    Args:
        caminho_origem: Caminho do PDF original.
        caminho_destino: Caminho do PDF de saída.
        documentos: Lista de Documentos com classificação definida.
        callback_progresso: Função(percentual: float) chamada durante o progresso.

    Returns:
        Número de páginas do PDF gerado.
    """
    docs_manter = [d for d in documentos if d.classificacao == "MANTER"]
    if not docs_manter:
        raise ValueError("Nenhum documento selecionado para manter.")

    reader = PdfReader(caminho_origem)
    writer = PdfWriter()

    total_paginas_manter = sum(d.num_paginas for d in docs_manter)
    paginas_processadas = 0

    for doc in docs_manter:
        # Página de início do documento no PDF de saída (para o bookmark)
        pagina_inicio_saida = len(writer.pages)

        for pag in range(doc.pagina_inicio, doc.pagina_fim + 1):
            if 0 <= pag < len(reader.pages):
                writer.add_page(reader.pages[pag])
                paginas_processadas += 1
                if callback_progresso and total_paginas_manter > 0:
                    callback_progresso(paginas_processadas / total_paginas_manter)

        # Adicionar bookmark preservando o título original
        if pagina_inicio_saida < len(writer.pages):
            writer.add_outline_item(doc.titulo, pagina_inicio_saida)

    with open(caminho_destino, "wb") as f:
        writer.write(f)

    return len(writer.pages)
