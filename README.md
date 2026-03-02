# Code Assistant (CLI)

Assistente de programação no terminal que lê/escreve **somente** dentro da pasta do projeto.

Ferramentas disponíveis para o agente:
- `list_files()` — lista arquivos de código (ignora .git, .venv, .env, *.bak, *.log…)
- `read_code(files)` — lê o conteúdo de arquivos
- `write_file(filepath, content)` — escreve arquivo (com backup automático .bak)

Histórico:
- salva em `.code_assistant/history.jsonl`

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="..."
python agent.py --path /caminho/do/projeto