# H.E.R.B.I.E

Bot de Perguntas e Respostas com voz neural em português.

Bot em Python com interface gráfica, entrada por voz e resposta falada. Ele responde a partir de uma base de conhecimento salva em `base_conhecimento.json` e aprende novas perguntas durante o uso, sem perder o que foi ensinado ao fechar o programa.

![Nova interface do H.E.R.B.I.E](assets/design.png)

## Funcionalidades

- Interface gráfica com Tkinter e histórico da conversa
- Pergunta digitada, com envio pelo botão ou pela tecla Enter
- Entrada por voz com reconhecimento de fala em português
- Voz neural do H.E.R.B.I.E com edge-tts, e gTTS como reserva, com opção de desligar a voz
- Base de conhecimento persistente em JSON
- Busca inteligente: ignora acentos e pontuação e aceita perguntas parecidas
- Aba para ensinar novas perguntas e respostas
- Microfone e áudio em threads separadas, sem congelar a janela
- Base inicial com perguntas de informática e conhecimentos gerais

## Baixar o executável (Windows)

Baixe o **BotDeVoz.exe** na página de lançamentos:
https://github.com/renanmatheuslabrantes/Bot_De_Voz/releases/latest

É só executar, sem instalar Python. O arquivo `base_conhecimento.json` será criado ao lado do executável para guardar o que o bot aprender.

## Requisitos

- Python 3.10 ou superior
- Microfone, para usar a entrada por voz
- Internet, para o reconhecimento de fala do Google e para o gTTS

## Instalação

```bash
git clone https://github.com/renanmatheuslabrantes/Bot_De_Voz.git
cd Bot_De_Voz
pip install -r requirements.txt
```

## Uso

```bash
python Bot_De_Voz.py
```

1. Digite a pergunta e aperte **Enter**, ou clique em **🎤 Falar** e fale.
2. A resposta aparece no histórico e é falada, se a opção **Responder com voz** estiver marcada.
3. Para ensinar algo novo, abra a aba **Adicionar Conhecimento**, preencha pergunta e resposta e clique em adicionar. Fica salvo em `base_conhecimento.json`.

## Estrutura

```text
Bot_De_Voz/
├── Bot_De_Voz.py            # Interface, voz e regras do bot
├── base_conhecimento.json   # Perguntas e respostas salvas
├── requirements.txt         # Dependências
├── iniciar_bot.bat          # Instala e inicia no Windows
├── gerar_executavel.bat     # Gera o BotDeVoz.exe localmente
├── assets/                  # Ícone do bot
├── LICENSE
└── README.md
```

## Autor

**Renan Matheus Linhares Abrantes**

- LinkedIn: [linkedin.com/in/renanmabrantes](https://linkedin.com/in/renanmabrantes)
- GitHub: [github.com/renanmatheuslabrantes](https://github.com/renanmatheuslabrantes)

## Licença

Projeto sob licença MIT. Veja o arquivo [LICENSE](LICENSE).
