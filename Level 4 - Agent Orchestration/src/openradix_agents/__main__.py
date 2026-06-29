"""
__main__.py
===========
CLI entry point for the OpenRADIX agent pipeline.

Usage::

    python -m openradix_agents run --company "Blinkit"          # full pipeline
    python -m openradix_agents run --company "Blinkit" --only research
    python -m openradix_agents run --company "Blinkit" --only test
    python -m openradix_agents doctor                           # API health check
    python -m openradix_agents --help
"""

import argparse
import sys
import time


def _run(args):
    """Execute the agent pipeline."""
    company = args.company
    only = args.only

    print(f"\n{'=' * 60}")
    print(f"  OpenRADIX Agent Pipeline -- {company}")
    print(f"{'=' * 60}\n")

    start = time.time()

    # --only research
    if only in (None, "research"):
        from openradix_agents.research_agent import run_research

        print("-- Milestone 3: Research Agent (multi-LLM fan-out) --")
        research_results = run_research(company)
        print()

        if only == "research":
            _done(start)
            return

    # --only consolidation (or full pipeline)
    if only in (None, "consolidation"):
        from openradix_agents.consolidation_agent import run_consolidation

        print("-- Milestone 4: Consolidation Agent (Golden Record) --")
        golden = run_consolidation(company)
        print()

        if only == "consolidation":
            _done(start)
            return

    # --only skills
    if only in (None, "skills"):
        from openradix_agents.skill_matrix_agent import run_skill_matrix

        print("-- Milestone 5a: Skill Matrix Agent --")
        run_skill_matrix(company)
        print()

        if only == "skills":
            _done(start)
            return

    # --only hiring
    if only in (None, "hiring"):
        from openradix_agents.hiring_agent import run_hiring

        print("-- Milestone 5b: Hiring Agent --")
        run_hiring(company)
        print()

        if only == "hiring":
            _done(start)
            return

    # --only test
    if only in (None, "test"):
        from openradix_agents.testing_agent import run_testing

        print("-- Milestone 6: Testing Agent (Level-3 quality checks) --")
        run_testing(company)
        print()

    _done(start)


def _doctor(args):
    """Run the provider health check."""
    from openradix_agents.doctor import run_doctor

    print("\n  OpenRADIX Doctor -- checking API connectivity\n")
    ok = run_doctor()
    print()
    sys.exit(0 if ok else 1)


def _done(start: float):
    elapsed = time.time() - start
    print(f"{'=' * 60}")
    print(f"  Done in {elapsed:.1f}s")
    print(f"{'=' * 60}\n")


def main():
    parser = argparse.ArgumentParser(
        prog="openradix_agents",
        description="Multi-agent research pipeline for OpenRADIX company data.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # -- run ----------------------------------------------------------------
    run_parser = subparsers.add_parser(
        "run",
        help="Run the agent pipeline for a company.",
    )
    run_parser.add_argument(
        "--company", "-c",
        required=True,
        help="Company name to research (e.g. 'Blinkit').",
    )
    run_parser.add_argument(
        "--only",
        choices=["research", "consolidation", "skills", "hiring", "test"],
        default=None,
        help="Run only a specific agent (default: run all).",
    )
    run_parser.set_defaults(func=_run)

    # -- doctor ------------------------------------------------------------
    doctor_parser = subparsers.add_parser(
        "doctor",
        help="Check API key connectivity for all providers.",
    )
    doctor_parser.set_defaults(func=_doctor)

    # -- dispatch ----------------------------------------------------------
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
