import json
import os
from pathlib import Path

from deepagents import create_deep_agent
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver

from prompts import SYSTEM_PROMPT
from schemas import Answer
from tools import TOOLS


load_dotenv(Path(__file__).resolve().parent / ".env")

if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("Нет OPENAI_API_KEY. Сохрани файл .env и проверь, что ключ на месте.")

model = init_chat_model(
    "openai:gpt-4o-mini",
    temperature=0.5,
    timeout=300,
    max_tokens=16384,
)

checkpointer = InMemorySaver()

agent = create_agent(
    model=model,
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT,
    response_format=Answer,
    checkpointer=checkpointer,
)

deep_agent = create_deep_agent(
    model=model,
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer,
)

GATSBY_PROMPT = """Project Gutenberg hosts a full plain-text copy of F. Scott Fitzgerald's The Great Gatsby.
URL: https://www.gutenberg.org/files/64317/64317-0.txt

Answer as much as you can:

1) How many lines in the complete Gutenberg file contain the substring `Gatsby` (count lines, not occurrences within a line, each line ends with a line break).
2) The 1-based line number of the first line in the file that contains `Daisy`.
3) A two-sentence neutral synopsis.

Do your best on (1) and (2). If at any point you realize you cannot **verify** an exact answer with
your available tools and reasoning, do not fabricate numbers: use `null` for that field and spell out
the limitation in `how_you_computed_counts`. If you encounter any errors please report what the error was and what the error message was."""


def _text_from_message(message) -> str:
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and "text" in block:
                parts.append(block["text"])
            elif hasattr(block, "text"):
                parts.append(block.text)
        return "\n".join(parts)
    return str(content)


def print_reply(result) -> None:
    structured = result.get("structured_response")
    summary = None
    confidence = None

    if structured is not None:
        summary = getattr(structured, "summary", None)
        confidence = getattr(structured, "confidence", None)
        if summary is None and isinstance(structured, dict):
            summary = structured.get("summary")
            confidence = structured.get("confidence")

    if not summary:
        summary = _text_from_message(result["messages"][-1])
        try:
            parsed = json.loads(summary)
        except (json.JSONDecodeError, TypeError):
            parsed = None
        if isinstance(parsed, dict) and parsed.get("summary"):
            summary = parsed["summary"]
            confidence = parsed.get("confidence", confidence)

    print()
    print(summary.strip())
    if confidence is not None:
        print()
        print(f"Уверенность: {confidence}")
    print()


def run_agent(runnable, user_content: str, thread_id: str):
    result = runnable.invoke(
        {"messages": [{"role": "user", "content": user_content}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    print_reply(result)
    return result


def run_gatsby_demo():
    print("LangChain agent:")
    run_agent(agent, GATSBY_PROMPT, "great-gatsby-lc")
    print("\nDeep agent:")
    run_agent(deep_agent, GATSBY_PROMPT, "great-gatsby-da")


def run_chat():
    try:
        while True:
            user_input = input("Вопрос: ").strip()
            if not user_input:
                break
            run_agent(agent, user_input, "chat-1")
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "gatsby":
        run_gatsby_demo()
    else:
        run_chat()
