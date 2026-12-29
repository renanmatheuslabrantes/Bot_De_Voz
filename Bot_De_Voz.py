"""H.E.R.B.I.E, bot de perguntas e respostas com voz.

Autor original: Renan Matheus.
Melhorias: base persistente em JSON, busca por semelhança, histórico,
threads para microfone e áudio, e opção de ligar/desligar a voz.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import threading
import unicodedata
from difflib import get_close_matches
from pathlib import Path

import tkinter as tk
from tkinter import messagebox, ttk

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
PASTA_DADOS = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else BASE_DIR
ARQUIVO_BASE = PASTA_DADOS / "base_conhecimento.json"

BASE_PADRAO = {
    "qual é o seu nome": "Eu sou o H.E.R.B.I.E, seu assistente virtual, Destruidor de galáxias e rei dos reinos sem conhecimento.",
    "qual o seu nome": "Eu sou o H.E.R.B.I.E, seu assistente virtual, Destruidor de galáxias e rei dos reinos sem conhecimento.",
    "seu nome": "Eu sou o H.E.R.B.I.E, seu assistente virtual, Destruidor de galáxias e rei dos reinos sem conhecimento.",
    "quem é você": "Eu sou o H.E.R.B.I.E, um robô assistente que responde perguntas e aprende com você.",
    "qual é a capital do brasil": "A capital do Brasil é Brasília.",
    "o que é html": "HTML é a linguagem de marcação usada para estruturar páginas da web.",
    "o que é css": "CSS é a linguagem usada para estilizar páginas da web, definindo cores, fontes e layout.",
    "o que é javascript": "JavaScript é a linguagem de programação que traz interatividade para páginas da web.",
    "o que é um algoritmo": "Um algoritmo é uma sequência de passos para resolver um problema.",
    "o que é hardware": "Hardware é a parte física do computador, como processador, memória e disco.",
    "o que é software": "Software é a parte lógica do computador: programas, aplicativos e sistemas.",
    "quem te criou": "Fui criado pelo Renan Matheus, professor de informática.",
    "oi": "Olá! Pode me fazer uma pergunta ou me ensinar algo novo na aba Adicionar Conhecimento.",
    "tchau": "Até logo! Foi bom conversar com você.",
}


def normalizar(texto: str) -> str:
    """Remove acentos, pontuação e espaços extras para comparar perguntas."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


class BotPerguntasRespostas:
    def __init__(self, arquivo_base: Path = ARQUIVO_BASE):
        self.arquivo_base = arquivo_base
        self.base_conhecimento: dict[str, str] = {}
        self.perguntas_feitas = 0
        self._carregar()

    def _carregar(self) -> None:
        dados = {}
        if self.arquivo_base.exists():
            try:
                dados = json.loads(self.arquivo_base.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                dados = {}
        if not isinstance(dados, dict) or not dados:
            dados = BASE_PADRAO
        self.base_conhecimento = {
            normalizar(pergunta): str(resposta)
            for pergunta, resposta in dados.items()
            if normalizar(pergunta) and str(resposta).strip()
        }
        self._salvar()

    def _salvar(self) -> None:
        try:
            self.arquivo_base.write_text(
                json.dumps(self.base_conhecimento, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def responder_pergunta(self, pergunta: str) -> str:
        self.perguntas_feitas += 1
        chave = normalizar(pergunta)
        if chave in self.base_conhecimento:
            return self.base_conhecimento[chave]
        parecidas = get_close_matches(chave, self.base_conhecimento.keys(), n=1, cutoff=0.72)
        if parecidas:
            return self.base_conhecimento[parecidas[0]]
        return (
            "Desculpe, ainda não sei responder isso. "
            "Você pode me ensinar na aba Adicionar Conhecimento."
        )

    def adicionar_conhecimento(self, pergunta: str, resposta: str) -> None:
        self.base_conhecimento[normalizar(pergunta)] = resposta.strip()
        self._salvar()

    def total_conhecimento(self) -> int:
        return len(self.base_conhecimento)


VOZ_HERBIE = "pt-BR-AntonioNeural"


def reproduzir_audio(texto: str) -> None:
    """Fala com a voz neural do H.E.R.B.I.E, com gTTS como reserva."""
    import asyncio
    import pygame

    arquivo = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp:
            arquivo = temp.name
        try:
            import edge_tts

            async def gerar() -> None:
                comunicador = edge_tts.Communicate(
                    texto, VOZ_HERBIE, rate="+8%", pitch="+12Hz"
                )
                await comunicador.save(arquivo)

            asyncio.run(gerar())
        except Exception:
            from gtts import gTTS

            gTTS(text=texto, lang="pt-br").save(arquivo)
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(arquivo)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        pygame.mixer.music.unload()
    finally:
        if arquivo and os.path.exists(arquivo):
            os.remove(arquivo)


def capturar_audio() -> str | None:
    """Captura áudio do microfone e converte em texto."""
    import speech_recognition as sr

    reconhecedor = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            reconhecedor.adjust_for_ambient_noise(source, duration=0.6)
            audio = reconhecedor.listen(source, timeout=5, phrase_time_limit=12)
        return reconhecedor.recognize_google(audio, language="pt-BR")
    except (sr.UnknownValueError, sr.WaitTimeoutError):
        return None
    except sr.RequestError:
        return None


class BotGUI:
    CORES = {
        "fundo": "#0f172a",
        "painel": "#1e293b",
        "painel_claro": "#273449",
        "texto": "#f8fafc",
        "texto_suave": "#94a3b8",
        "destaque": "#facc15",
        "azul": "#38bdf8",
        "verde": "#22c55e",
    }

    def __init__(self, master: tk.Tk, bot: BotPerguntasRespostas):
        self.master = master
        self.bot = bot
        self.voz_ativa = tk.BooleanVar(value=True)
        self.ocupado = False
        c = self.CORES

        master.title("H.E.R.B.I.E")
        master.geometry("560x760")
        master.minsize(460, 620)
        master.configure(bg=c["fundo"])

        cabecalho = tk.Frame(master, bg=c["fundo"], padx=22, pady=14)
        cabecalho.pack(fill=tk.X)
        icone = BASE_DIR / "assets" / "bot_icon.png"
        if icone.exists():
            self.icone_janela = tk.PhotoImage(file=str(icone)).subsample(4, 4)
            master.iconphoto(True, self.icone_janela)
            self.icone_cabecalho = tk.PhotoImage(file=str(icone)).subsample(7, 7)
            tk.Label(cabecalho, image=self.icone_cabecalho, bg=c["fundo"]).pack(side=tk.LEFT, padx=(0, 14))
        textos = tk.Frame(cabecalho, bg=c["fundo"])
        textos.pack(side=tk.LEFT, anchor=tk.W)
        tk.Label(textos, text="H.E.R.B.I.E", bg=c["fundo"], fg=c["texto"],
                 font=("Segoe UI", 22, "bold")).pack(anchor=tk.W)
        tk.Label(textos, text="Seu robô assistente. Pergunte digitando ou falando.",
                 bg=c["fundo"], fg=c["texto_suave"], font=("Segoe UI", 10)).pack(anchor=tk.W, pady=(3, 0))

        style = ttk.Style(master)
        style.theme_use("clam")
        style.configure("TNotebook", background=c["fundo"], borderwidth=0)
        style.configure("TNotebook.Tab", background=c["painel"], foreground=c["texto_suave"],
                        padding=(18, 9), font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", c["destaque"])],
                  foreground=[("selected", "#111827")])
        style.configure("TFrame", background=c["painel"])
        style.configure("TLabel", background=c["painel"], foreground=c["texto"], font=("Segoe UI", 10))
        style.configure("TCheckbutton", background=c["painel"], foreground=c["texto"], font=("Segoe UI", 10))
        style.map("TCheckbutton", background=[("active", c["painel"])])
        style.configure("TEntry", fieldbackground=c["fundo"], foreground=c["texto"],
                        insertcolor=c["texto"], bordercolor=c["painel_claro"], padding=10)

        self.notebook = ttk.Notebook(master)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=18, pady=(0, 18))
        self.frame_perguntas = ttk.Frame(self.notebook, padding="16")
        self.frame_adicionar = ttk.Frame(self.notebook, padding="16")
        self.notebook.add(self.frame_perguntas, text="💬  Perguntar")
        self.notebook.add(self.frame_adicionar, text="🧠  Ensinar o bot")

        self._setup_perguntas_tab()
        self._setup_adicionar_tab()
        self._registrar("Bot", "Olá! Eu sou o H.E.R.B.I.E. Pergunte digitando, aperte Enter ou use o microfone.")

    def _botao(self, pai, texto, comando, cor):
        return tk.Button(pai, text=texto, command=comando, bg=cor, fg="#111827",
                         activebackground=cor, activeforeground="#111827", relief=tk.FLAT,
                         font=("Segoe UI", 10, "bold"), padx=16, pady=9, cursor="hand2", borderwidth=0)

    def _setup_perguntas_tab(self) -> None:
        c = self.CORES
        self.historico = tk.Text(
            self.frame_perguntas, wrap=tk.WORD, height=12, state=tk.DISABLED,
            bg=c["fundo"], fg=c["texto"], relief=tk.FLAT, padx=16, pady=14,
            font=("Segoe UI", 11), spacing3=8,
        )
        self.historico.tag_configure("voce", foreground=c["azul"], font=("Segoe UI", 11, "bold"))
        self.historico.tag_configure("bot", foreground=c["destaque"], font=("Segoe UI", 11, "bold"))
        self.historico.pack(fill=tk.BOTH, expand=True, pady=(0, 14))

        linha = ttk.Frame(self.frame_perguntas)
        linha.pack(fill=tk.X)
        self.pergunta_entry = ttk.Entry(linha, font=("Segoe UI", 11))
        self.pergunta_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.pergunta_entry.bind("<Return>", lambda _event: self.enviar_pergunta())
        self.pergunta_entry.focus_set()

        self.enviar_btn = self._botao(linha, "Enviar ➜", self.enviar_pergunta, c["destaque"])
        self.enviar_btn.pack(side=tk.LEFT, padx=(10, 0))
        self.mic_btn = self._botao(linha, "🎤 Falar", self.ativar_voz, c["azul"])
        self.mic_btn.pack(side=tk.LEFT, padx=(10, 0))

        opcoes = ttk.Frame(self.frame_perguntas)
        opcoes.pack(fill=tk.X, pady=(14, 0))
        ttk.Checkbutton(opcoes, text="🔊 Responder com voz", variable=self.voz_ativa).pack(side=tk.LEFT)
        self.status = ttk.Label(opcoes, text="", foreground=c["azul"])
        self.status.pack(side=tk.RIGHT)

    def _setup_adicionar_tab(self) -> None:
        c = self.CORES
        ttk.Label(self.frame_adicionar, text="Nova pergunta", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, pady=(0, 6))
        self.nova_pergunta_entry = ttk.Entry(self.frame_adicionar, font=("Segoe UI", 11))
        self.nova_pergunta_entry.pack(fill=tk.X, pady=(0, 16))

        ttk.Label(self.frame_adicionar, text="Resposta do bot", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, pady=(0, 6))
        self.nova_resposta_text = tk.Text(
            self.frame_adicionar, wrap=tk.WORD, height=9, bg=c["fundo"], fg=c["texto"],
            insertbackground=c["texto"], relief=tk.FLAT, padx=14, pady=12, font=("Segoe UI", 11),
        )
        self.nova_resposta_text.pack(fill=tk.X, pady=(0, 16))

        self._botao(self.frame_adicionar, "🧠  Ensinar e salvar", self.adicionar_conhecimento, c["verde"]).pack(fill=tk.X)

        self.total_label = ttk.Label(self.frame_adicionar, text="", foreground=c["texto_suave"], wraplength=460)
        self.total_label.pack(pady=(18, 0))
        self._atualizar_total()

    def _atualizar_total(self) -> None:
        self.total_label.config(
            text=f"O bot conhece {self.bot.total_conhecimento()} perguntas. "
            "Tudo fica salvo em base_conhecimento.json."
        )

    def _registrar(self, autor: str, texto: str) -> None:
        self.historico.config(state=tk.NORMAL)
        tag = "voce" if autor == "Você" else "bot"
        icone = "🧑 Você" if autor == "Você" else "⚡ H.E.R.B.I.E"
        self.historico.insert(tk.END, f"{icone}\n", tag)
        self.historico.insert(tk.END, f"{texto}\n\n")
        self.historico.see(tk.END)
        self.historico.config(state=tk.DISABLED)

    def _definir_status(self, texto: str) -> None:
        self.master.after(0, lambda: self.status.config(text=texto))

    def enviar_pergunta(self) -> None:
        pergunta = self.pergunta_entry.get().strip()
        if not pergunta:
            messagebox.showwarning("Pergunta vazia", "Digite uma pergunta primeiro.")
            return
        self.pergunta_entry.delete(0, tk.END)
        self._registrar("Você", pergunta)
        resposta = self.bot.responder_pergunta(pergunta)
        self._registrar("Bot", resposta)
        if self.voz_ativa.get():
            threading.Thread(target=self._falar, args=(resposta,), daemon=True).start()

    def _falar(self, texto: str) -> None:
        try:
            self._definir_status("🔊 Falando...")
            reproduzir_audio(texto)
        except Exception:
            self._definir_status("Não consegui reproduzir o áudio.")
            return
        self._definir_status("")

    def ativar_voz(self) -> None:
        if self.ocupado:
            return
        self.ocupado = True
        self.mic_btn.config(state=tk.DISABLED, text="🎤 Ouvindo...")
        self.status.config(text="Fale agora...")
        threading.Thread(target=self._ouvir, daemon=True).start()

    def _ouvir(self) -> None:
        try:
            pergunta = capturar_audio()
        except Exception:
            pergunta = None
        self.master.after(0, lambda: self._terminar_escuta(pergunta))

    def _terminar_escuta(self, pergunta: str | None) -> None:
        self.ocupado = False
        self.mic_btn.config(state=tk.NORMAL, text="🎤 Falar")
        self.status.config(text="")
        if not pergunta:
            messagebox.showinfo(
                "Não entendi",
                "Não consegui entender. Verifique o microfone e tente novamente.",
            )
            return
        self.pergunta_entry.delete(0, tk.END)
        self.pergunta_entry.insert(0, pergunta)
        self.enviar_pergunta()

    def adicionar_conhecimento(self) -> None:
        nova_pergunta = self.nova_pergunta_entry.get().strip()
        nova_resposta = self.nova_resposta_text.get("1.0", tk.END).strip()
        if not nova_pergunta or not nova_resposta:
            messagebox.showerror("Erro", "Preencha a pergunta e a resposta.")
            return
        self.bot.adicionar_conhecimento(nova_pergunta, nova_resposta)
        self.nova_pergunta_entry.delete(0, tk.END)
        self.nova_resposta_text.delete("1.0", tk.END)
        self._atualizar_total()
        messagebox.showinfo("Sucesso", "Conhecimento salvo. Ele continua lá quando reabrir o bot.")


if __name__ == "__main__":
    bot = BotPerguntasRespostas()
    root = tk.Tk()
    BotGUI(root, bot)
    root.mainloop()

    ## feito por Renan Matheus ##
