import argparse
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI

from call_function import AVAILABLE_FUNCTIONS, call_function
from prompts import system_prompt
from rate_limiter import RateLimiter

MAX_ITERATIONS_DEFAULT = 100


@dataclass
class Config:
    """Configuration for the chatbot application."""

    model: str = "openrouter/free"
    max_iterations: int = MAX_ITERATIONS_DEFAULT
    rate_limit_calls: int = 5
    rate_limit_period: float = 60.0
    working_directory: str = "."
    verbose: bool = False
    conversation_history_file: Path | None = None

    @classmethod
    def from_args(cls, args: argparse.Namespace) -> "Config":
        """Create Config from parsed command-line arguments."""
        return cls(
            model=getattr(args, "model", cls.model),
            max_iterations=getattr(args, "max_iterations", cls.max_iterations),
            rate_limit_calls=getattr(args, "rate_limit_calls", cls.rate_limit_calls),
            rate_limit_period=getattr(args, "rate_limit_period", cls.rate_limit_period),
            working_directory=getattr(args, "working_directory", cls.working_directory),
            verbose=getattr(args, "verbose", cls.verbose),
            conversation_history_file=getattr(
                args, "conversation_history_file", cls.conversation_history_file
            ),
        )


def get_env_var(var_name: str) -> str:
    """Retrieve an environment variable or raise RuntimeError if missing."""
    try:
        return os.environ[var_name]
    except KeyError:
        raise RuntimeError(f"{var_name} does not exist")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument(
        "--working-directory",
        default=".",
        help="Working directory for file operations (default: current directory)",
    )
    parser.add_argument(
        "--model",
        default="openrouter/free",
        help="Model to use for chat completions (default: openrouter/free)",
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=MAX_ITERATIONS_DEFAULT,
        help="Maximum number of iterations per conversation turn (default: 30)",
    )
    parser.add_argument(
        "--rate-limit-calls",
        type=int,
        default=5,
        help="Maximum number of API calls per rate limit period (default: 5)",
    )
    parser.add_argument(
        "--rate-limit-period",
        type=float,
        default=60.0,
        help="Rate limit period in seconds (default: 60.0)",
    )
    parser.add_argument(
        "--conversation-history",
        type=str,
        default=None,
        help="Path to conversation history file to load/save (default: None)",
    )
    return parser.parse_args()


def create_client(api_key: str) -> OpenAI:
    """Create and configure the OpenAI client."""
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )


def build_initial_messages() -> List[Dict[str, str]]:
    """Build the initial message list with system prompt."""
    return [
        {"role": "system", "content": system_prompt},
    ]


def get_usage(response: Any) -> Any:
    """Extract usage info from a response, raising if missing."""
    if response.usage is None:
        raise RuntimeError("usage info is missing from response")
    return response.usage


def handle_tool_calls(
    message: Any,
    messages: List[Dict[str, Any]],
    verbose: bool,
    working_directory: str = ".",
) -> None:
    """Process tool calls from the assistant message and append results."""
    for tool_call in message.tool_calls:
        function_args = json.loads(tool_call.function.arguments or "{}")
        result_message = call_function(tool_call, verbose, working_directory)
        messages.append(result_message)

        if result_message.get("content") is None:
            raise RuntimeError("no content")
        if verbose:
            print("-> Tool response:")
            print(f"{result_message['content']}")


def run_conversation_turn(
    client: OpenAI,
    messages: List[Dict[str, Any]],
    verbose: bool,
    rate_limiter: RateLimiter,
    start_time: float,
    working_directory: str = ".",
) -> bool:
    """
    Run a single turn of the agent loop.
    Returns True if the conversation should continue, False if max iterations exceeded.
    """
    for i in range(MAX_ITERATIONS_DEFAULT):
        elapsed = time.time() - start_time

        print(f"Iteration {i}: Elapsed time since start: {elapsed:.2f} seconds")
        rate_limiter.wait_if_needed()
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            temperature=0,
            tools=AVAILABLE_FUNCTIONS,
        )

        usage = get_usage(response)

        if verbose:
            print(f"User prompt:\n{messages[-1]['content']}")
            print(f"Prompt tokens: {usage.prompt_tokens}")
            print(f"Response tokens: {usage.completion_tokens}")

        print("Response:")

        message = response.choices[0].message
        messages.append(message)

        if message.tool_calls:
            handle_tool_calls(message, messages, verbose, working_directory)
        else:
            print(message.content)
            return True

    print("max iterations exceeded")
    return False


def main() -> None:
    """Entry point for the chatbot application."""
    args = parse_args()
    load_dotenv()

    api_key = get_env_var("OPENROUTER_API_KEY")
    client = create_client(api_key)
    messages = build_initial_messages()
    rate_limiter = RateLimiter(max_calls=args.rate_limit_calls, period=args.rate_limit_period)

    # Load conversation history if provided
    config = Config.from_args(args)
    if config.conversation_history_file and config.conversation_history_file.exists():
        try:
            messages = json.loads(
                config.conversation_history_file.read_text()
            )
            # Re-add system prompt at the beginning
            messages.insert(0, {"role": "system", "content": system_prompt})
            print(f"Loaded conversation history from {config.conversation_history_file}")
        except (json.JSONDecodeError, Exception) as e:
            print(f"Warning: Could not load conversation history: {e}")

    print("Chatbot started. Type '/exit' or '/quit' to end the conversation.")
    print("=" * 50)

    while True:
        try:
            user_prompt = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_prompt.lower() in ("/exit", "/quit"):
            print("Goodbye!")
            break

        if user_prompt.lower() == "/clear":
            # Clear the message list, keeping only the system prompt
            messages.clear()
            messages.extend(build_initial_messages())
            print("Message list cleared.")
            continue

        if not user_prompt:
            continue

        # Add user message to conversation history
        messages.append({"role": "user", "content": user_prompt})

        # Save conversation history after each turn
        if config.conversation_history_file:
            try:
                config.conversation_history_file.write_text(json.dumps(messages, indent=2))
            except Exception as e:
                print(f"Warning: Could not save conversation history: {e}")

        start_time = time.time()
        should_continue = run_conversation_turn(
            client, messages, args.verbose, rate_limiter, start_time, args.working_directory
        )

        if not should_continue:
            print("Conversation ended due to max iterations.")
            break


if __name__ == "__main__":
    main()