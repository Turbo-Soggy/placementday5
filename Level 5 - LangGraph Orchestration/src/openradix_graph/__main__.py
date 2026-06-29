"""
__main__.py
===========
CLI entry point for the LangGraph state machine.

Usage::

    python -m openradix_graph run --company "Blinkit"
    python -m openradix_graph doctor
"""

import argparse
import sys
import time

from openradix_graph.graph import build_graph
from openradix_graph.state import GraphState


def _run(args):
    """Execute the state machine."""
    company = args.company

    print(f"\n{'=' * 60}")
    print(f"  OpenRADIX Graph Pipeline -- {company}")
    print(f"{'=' * 60}\n")

    start = time.time()

    # Initialize the graph and state
    app = build_graph()
    initial_state = GraphState(
        company=company,
        research_results=[],
        valid_providers=set(),
        golden_record={},
        validation_failures=[],
        skill_matrix=[],
        hiring_recommendations={},
        attempts={},
        log=[],
        db_status="",
        db_error=None
    )

    # Run the graph and stream updates
    try:
        final_state = None
        for step in app.stream(initial_state):
            # step is a dict like {'node_name': state_updates}
            for node_name, updates in step.items():
                print(f"[{node_name.upper()}] Node completed.")
                
                # Print any new log lines
                logs = updates.get("log", [])
                for msg in logs:
                    print(f"    {msg}")
                
            # Keep track of the latest state to access at the end
            final_state = step
            
    except Exception as e:
        print(f"\n[FATAL ERROR] {e}")
        
    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"  Done in {elapsed:.1f}s")
    print(f"{'=' * 60}\n")


def _doctor(args):
    """Run the provider health check (ported from Level 4)."""
    # Assuming doctor.py was ported from Level 4 (though it wasn't strictly in the copy list)
    # Let me add the doctor script logic here directly if missing, or we can just import.
    try:
        from openradix_graph.doctor import run_doctor
        print("\n  OpenRADIX Graph Doctor -- checking API connectivity\n")
        ok = run_doctor()
        print()
        sys.exit(0 if ok else 1)
    except ImportError:
        print("Doctor module not found. Skipping.")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        prog="openradix_graph",
        description="Self-healing multi-agent research pipeline using LangGraph.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    run_parser = subparsers.add_parser("run", help="Run the graph pipeline.")
    run_parser.add_argument("--company", "-c", required=True, help="Company name (e.g. 'Blinkit').")
    run_parser.set_defaults(func=_run)

    doctor_parser = subparsers.add_parser("doctor", help="Check API key connectivity.")
    doctor_parser.set_defaults(func=_doctor)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
