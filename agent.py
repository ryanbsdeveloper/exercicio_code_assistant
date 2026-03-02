import argparse
from pathlib import Path

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

from tools import Workspace, log_event


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", help="Caminho do projeto")
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    project_path = Path(args.path).expanduser().resolve()

    if not project_path.is_dir():
        print("Caminho inválido.")
        return

    state_dir = Path(".code_assistant")
    state_dir.mkdir(exist_ok=True)

    log_path = state_dir / "history.jsonl"
    workspace = Workspace(
        root=project_path,
        log_path=log_path,
        dry_run=args.dry_run,
    )

    with open("instructions/system.txt", encoding="utf-8") as f:
        instructions = f.read()

    agent = Agent(
        name="Code Assistant",
        model=OpenAIChat(model_type=args.model),
        db=SqliteDb(db_file="tmp/agent.db"),
        instructions=instructions,
        add_history_to_context=True,
        num_history_runs=5,
        tools=[workspace],
        markdown=True,
        stream=True,
    )

    print("\nDigite o que quer fazer (q para sair)\n")

    while True:
        user_input = input("> ").strip()

        if not user_input:
            continue
        if user_input.lower() == "q":
            break

        log_event(log_path, "user", user_input)

        print("assistant> ", end="", flush=True)

        response = []
        for chunk in agent.run(user_input, stream=True):
            text = getattr(chunk, "content", "") or ""
            if text:
                response.append(text)
                print(text, end="", flush=True)

        print()
        log_event(log_path, "assistant", {"text": "".join(response).strip()})


if __name__ == "__main__":
    main()
