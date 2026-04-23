# demo/run_demo.py

import asyncio
import argparse
import sys
import os

# Add root project directory to Python path so imports work from any location
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def main():
    parser = argparse.ArgumentParser(description="ATL Local Demo")
    parser.add_argument(
        "--scenario",
        choices=["happy", "failure", "dry_run"],
        default="happy",
        help="Which scenario to run"
    )
    args = parser.parse_args()

    if args.scenario == "happy":
        from demo.scenarios.happy_path import run
    elif args.scenario == "failure":
        from demo.scenarios.mid_failure import run
    elif args.scenario == "dry_run":
        from demo.scenarios.dry_run import run

    await run()

if __name__ == "__main__":
    asyncio.run(main())