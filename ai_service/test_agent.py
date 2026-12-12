
import asyncio
import logging

from openai import OpenAIError

from agent import ask


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logging.getLogger("httpx").setLevel(logging.WARNING)


def main():

    print("HBntory AI Assistant")
    print("Type 'exit' to quit.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            answer = asyncio.run(ask(question))

            print("\nAssistant:", answer)
            print()

        except OpenAIError as error:
            print(
                "\nOpenAI request failed:",
                type(error).__name__
            )

        except Exception as error:
            print(
                "\nService error:",
                type(error).__name__
            )


if __name__ == "__main__":
    main()
