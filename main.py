"""
Filtro de PDF Processual (PJe)
Aplicativo para extrair peças principais de PDFs de processos do PJe.
"""

import os
import sys
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from pdf_parser import Documento, extrair_documentos, obter_total_paginas
from pdf_builder import gerar_pdf_filtrado

# Cores do escritório
COR_FUNDO = "#F5F0EB"
COR_TEXTO = "#2D2D2D"
COR_BOTAO = "#1B3A5C"
COR_DESTAQUE = "#2A7A6E"
COR_MANTER = "#2A7A6E"
COR_DESCARTAR = "#999999"
COR_BRANCO = "#FFFFFF"

FONTE_FAMILIA = "Segoe UI"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Filtro de PDF Processual")
        self.geometry("900x700")
        self.minsize(750, 550)
        self.configure(fg_color=COR_FUNDO)

        ctk.set_appearance_mode("light")

        self.caminho_pdf: str | None = None
        self.documentos: list[Documento] = []
        self.botoes_doc: list = []

        self._criar_interface()

    def _criar_interface(self):
        # Título
        titulo = ctk.CTkLabel(
            self, text="Filtro de PDF Processual",
            font=(FONTE_FAMILIA, 26, "bold"),
            text_color=COR_BOTAO,
        )
        titulo.pack(pady=(20, 5))

        subtitulo = ctk.CTkLabel(
            self, text="Extraia as peças principais de processos do PJe",
            font=(FONTE_FAMILIA, 13),
            text_color=COR_TEXTO,
        )
        subtitulo.pack(pady=(0, 15))

        # Frame de seleção
        frame_selecao = ctk.CTkFrame(self, fg_color=COR_FUNDO)
        frame_selecao.pack(fill="x", padx=30)

        self.btn_selecionar = ctk.CTkButton(
            frame_selecao, text="Selecionar PDF",
            font=(FONTE_FAMILIA, 14, "bold"),
            fg_color=COR_BOTAO, hover_color="#14304D",
            height=40, corner_radius=8,
            command=self._selecionar_pdf,
        )
        self.btn_selecionar.pack(side="left")

        self.lbl_arquivo = ctk.CTkLabel(
            frame_selecao, text="Nenhum arquivo selecionado",
            font=(FONTE_FAMILIA, 12),
            text_color=COR_TEXTO,
        )
        self.lbl_arquivo.pack(side="left", padx=15)

        # Frame de resumo
        self.frame_resumo = ctk.CTkFrame(self, fg_color=COR_BRANCO, corner_radius=10)
        self.frame_resumo.pack(fill="x", padx=30, pady=(15, 5))
        self.frame_resumo.pack_forget()

        self.lbl_resumo = ctk.CTkLabel(
            self.frame_resumo, text="",
            font=(FONTE_FAMILIA, 12),
            text_color=COR_TEXTO,
            justify="left",
        )
        self.lbl_resumo.pack(padx=15, pady=10, anchor="w")

        # Label de instrução
        self.lbl_instrucao = ctk.CTkLabel(
            self, text="",
            font=(FONTE_FAMILIA, 11),
            text_color=COR_DESCARTAR,
        )
        self.lbl_instrucao.pack(pady=(5, 2))

        # Frame scrollável para lista de documentos
        self.frame_lista = ctk.CTkScrollableFrame(
            self, fg_color=COR_FUNDO, corner_radius=0,
        )
        self.frame_lista.pack(fill="both", expand=True, padx=30, pady=(0, 5))

        # Frame inferior
        frame_inferior = ctk.CTkFrame(self, fg_color=COR_FUNDO)
        frame_inferior.pack(fill="x", padx=30, pady=(5, 15))

        self.barra_progresso = ctk.CTkProgressBar(
            frame_inferior, progress_color=COR_DESTAQUE,
            fg_color="#E0E0E0", height=8,
        )
        self.barra_progresso.pack(fill="x", pady=(0, 8))
        self.barra_progresso.set(0)

        self.lbl_status = ctk.CTkLabel(
            frame_inferior, text="",
            font=(FONTE_FAMILIA, 11),
            text_color=COR_DESTAQUE,
        )
        self.lbl_status.pack(anchor="w")

        self.btn_gerar = ctk.CTkButton(
            frame_inferior, text="Gerar PDF Filtrado",
            font=(FONTE_FAMILIA, 14, "bold"),
            fg_color=COR_DESTAQUE, hover_color="#1F6055",
            height=42, corner_radius=8,
            command=self._gerar_pdf,
            state="disabled",
        )
        self.btn_gerar.pack(pady=(8, 0), fill="x")

    def _selecionar_pdf(self):
        caminho = filedialog.askopenfilename(
            title="Selecionar PDF do PJe",
            filetypes=[("Arquivos PDF", "*.pdf")],
        )
        if not caminho:
            return

        self.caminho_pdf = caminho
        nome = Path(caminho).name
        if len(nome) > 60:
            nome = nome[:57] + "..."
        self.lbl_arquivo.configure(text=nome)

        # Processar em thread separada
        self.btn_selecionar.configure(state="disabled")
        self.btn_gerar.configure(state="disabled")
        self.lbl_status.configure(text="Lendo PDF e extraindo bookmarks...")
        self.barra_progresso.set(0)
        self.barra_progresso.configure(mode="indeterminate")
        self.barra_progresso.start()

        threading.Thread(target=self._processar_pdf, daemon=True).start()

    def _processar_pdf(self):
        try:
            total_paginas = obter_total_paginas(self.caminho_pdf)
            documentos = extrair_documentos(self.caminho_pdf)
            self.after(0, self._exibir_resultados, documentos, total_paginas)
        except ValueError as e:
            self.after(0, self._exibir_erro, str(e))
        except Exception as e:
            self.after(0, self._exibir_erro, f"Erro ao processar PDF: {e}")

    def _exibir_erro(self, mensagem: str):
        self.barra_progresso.stop()
        self.barra_progresso.configure(mode="determinate")
        self.barra_progresso.set(0)
        self.btn_selecionar.configure(state="normal")
        self.lbl_status.configure(text="")
        messagebox.showerror("Erro", mensagem)

    def _exibir_resultados(self, documentos: list[Documento], total_paginas: int):
        self.barra_progresso.stop()
        self.barra_progresso.configure(mode="determinate")
        self.barra_progresso.set(0)
        self.btn_selecionar.configure(state="normal")
        self.documentos = documentos

        mantidos = sum(1 for d in documentos if d.classificacao == "MANTER")
        descartados = len(documentos) - mantidos
        pags_mantidas = sum(d.num_paginas for d in documentos if d.classificacao == "MANTER")

        nome_processo = Path(self.caminho_pdf).stem
        resumo = (
            f"Processo: {nome_processo}\n"
            f"Total de páginas: {total_paginas}  |  "
            f"Documentos: {len(documentos)}  |  "
            f"Manter: {mantidos}  |  Descartar: {descartados}  |  "
            f"Páginas estimadas no PDF filtrado: {pags_mantidas}"
        )
        self.lbl_resumo.configure(text=resumo)
        self.frame_resumo.pack(fill="x", padx=30, pady=(15, 5))

        self.lbl_instrucao.configure(
            text="Clique em um documento para alternar entre MANTER e DESCARTAR"
        )

        self._popular_lista()
        self.btn_gerar.configure(state="normal")
        self.lbl_status.configure(text="Pronto. Revise a lista e gere o PDF filtrado.")

    def _popular_lista(self):
        # Limpar lista anterior
        for widget in self.frame_lista.winfo_children():
            widget.destroy()
        self.botoes_doc.clear()

        for doc in self.documentos:
            frame = ctk.CTkFrame(self.frame_lista, fg_color=COR_BRANCO, corner_radius=6, height=36)
            frame.pack(fill="x", pady=2, padx=2)
            frame.pack_propagate(False)

            cor = COR_MANTER if doc.classificacao == "MANTER" else COR_DESCARTAR
            tag = "MANTER" if doc.classificacao == "MANTER" else "DESCARTAR"

            lbl_tag = ctk.CTkLabel(
                frame, text=f" {tag} ",
                font=(FONTE_FAMILIA, 10, "bold"),
                text_color=COR_BRANCO,
                fg_color=cor,
                corner_radius=4,
                width=80,
            )
            lbl_tag.pack(side="left", padx=(8, 8), pady=4)

            # Truncar título se necessário
            titulo_display = doc.titulo
            if len(titulo_display) > 90:
                titulo_display = titulo_display[:87] + "..."

            lbl_titulo = ctk.CTkLabel(
                frame, text=titulo_display,
                font=(FONTE_FAMILIA, 11),
                text_color=COR_TEXTO,
                anchor="w",
            )
            lbl_titulo.pack(side="left", fill="x", expand=True, padx=(0, 5))

            lbl_pags = ctk.CTkLabel(
                frame, text=f"{doc.num_paginas} pág.",
                font=(FONTE_FAMILIA, 10),
                text_color=COR_DESCARTAR,
                width=60,
            )
            lbl_pags.pack(side="right", padx=(5, 10))

            self.botoes_doc.append((doc, frame, lbl_tag))

            # Bind clique em todo o frame e seus filhos
            for widget in [frame, lbl_tag, lbl_titulo, lbl_pags]:
                widget.bind("<Button-1>", lambda e, d=doc, f=frame, l=lbl_tag: self._alternar_doc(d, f, l))

    def _alternar_doc(self, doc: Documento, frame, lbl_tag):
        if doc.classificacao == "MANTER":
            doc.classificacao = "DESCARTAR"
        else:
            doc.classificacao = "MANTER"

        cor = COR_MANTER if doc.classificacao == "MANTER" else COR_DESCARTAR
        tag = "MANTER" if doc.classificacao == "MANTER" else "DESCARTAR"
        lbl_tag.configure(text=f" {tag} ", fg_color=cor)

        self._atualizar_resumo()

    def _atualizar_resumo(self):
        mantidos = sum(1 for d in self.documentos if d.classificacao == "MANTER")
        descartados = len(self.documentos) - mantidos
        pags_mantidas = sum(d.num_paginas for d in self.documentos if d.classificacao == "MANTER")
        total_paginas = obter_total_paginas(self.caminho_pdf) if self.caminho_pdf else 0

        nome_processo = Path(self.caminho_pdf).stem if self.caminho_pdf else ""
        resumo = (
            f"Processo: {nome_processo}\n"
            f"Total de páginas: {total_paginas}  |  "
            f"Documentos: {len(self.documentos)}  |  "
            f"Manter: {mantidos}  |  Descartar: {descartados}  |  "
            f"Páginas estimadas no PDF filtrado: {pags_mantidas}"
        )
        self.lbl_resumo.configure(text=resumo)

    def _gerar_pdf(self):
        if not self.caminho_pdf or not self.documentos:
            return

        mantidos = [d for d in self.documentos if d.classificacao == "MANTER"]
        if not mantidos:
            messagebox.showwarning("Aviso", "Nenhum documento selecionado para manter.")
            return

        # Definir caminho de saída
        pasta = Path(self.caminho_pdf).parent
        nome_base = Path(self.caminho_pdf).stem
        caminho_saida = str(pasta / f"{nome_base}_filtrado.pdf")

        self.btn_gerar.configure(state="disabled")
        self.btn_selecionar.configure(state="disabled")
        self.lbl_status.configure(text="Gerando PDF filtrado...")
        self.barra_progresso.set(0)

        threading.Thread(
            target=self._executar_geracao,
            args=(caminho_saida,),
            daemon=True,
        ).start()

    def _executar_geracao(self, caminho_saida: str):
        try:
            def progresso(p):
                self.after(0, self.barra_progresso.set, p)

            total = gerar_pdf_filtrado(
                self.caminho_pdf, caminho_saida, self.documentos, progresso,
            )
            self.after(0, self._geracao_concluida, caminho_saida, total)
        except Exception as e:
            self.after(0, self._exibir_erro, f"Erro ao gerar PDF: {e}")
            self.after(0, lambda: self.btn_gerar.configure(state="normal"))
            self.after(0, lambda: self.btn_selecionar.configure(state="normal"))

    def _geracao_concluida(self, caminho: str, total_paginas: int):
        self.barra_progresso.set(1.0)
        self.btn_gerar.configure(state="normal")
        self.btn_selecionar.configure(state="normal")
        self.lbl_status.configure(
            text=f"PDF gerado com sucesso! {total_paginas} páginas."
        )
        messagebox.showinfo(
            "Sucesso",
            f"PDF filtrado gerado com sucesso!\n\n"
            f"Páginas: {total_paginas}\n"
            f"Arquivo: {caminho}",
        )


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
