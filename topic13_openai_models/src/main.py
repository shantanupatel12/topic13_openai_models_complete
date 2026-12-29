"""Command-line entry point for Topic 13."""
import argparse
from .client import complete
from .ledger import append_usage
from .parameters import run_experiment
from .policy import choose_model
from .streaming import stream_text

def main():
    parser = argparse.ArgumentParser(description="Topic 13 OpenAI Models implementation")
    parser.add_argument("task", choices=["client", "parameters", "stream", "policy"])
    parser.add_argument("--prompt", default="Explain why automated tests are useful.")
    parser.add_argument("--description", default="Write a short welcome message.")
    args = parser.parse_args()
    if args.task == "client":
        text, response = complete([{"role":"user","content":args.prompt}])
        append_usage("gpt-4o-mini", response.usage, "outputs/usage.jsonl")
        print(text)
    elif args.task == "parameters":
        run_experiment()
    elif args.task == "stream":
        for chunk in stream_text([{"role":"user","content":args.prompt}]):
            print(chunk, end="", flush=True)
        print()
    else:
        print(choose_model(args.description))

if __name__ == "__main__":
    main()
