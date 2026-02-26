"""Command-line interface for the Task Scheduler."""

import argparse
import time
from datetime import datetime

from scheduler import TaskScheduler
from task import Task


def demo():
    """Run a short demonstration of the task scheduler."""
    scheduler = TaskScheduler(poll_interval=1)

    results = []

    def greet():
        msg = f"[{datetime.now().strftime('%H:%M:%S')}] Hello from the task scheduler!"
        print(msg)
        results.append(msg)

    def tick():
        msg = f"[{datetime.now().strftime('%H:%M:%S')}] Tick (repeating every 2 s)"
        print(msg)
        results.append(msg)

    one_time = Task(name="Greeting", action=greet, scheduled_time=datetime.now())
    repeating = Task(name="Ticker", action=tick, interval_seconds=2)

    scheduler.add_task(one_time)
    scheduler.add_task(repeating)

    print("Starting scheduler (runs for 7 seconds)…")
    scheduler.start()
    time.sleep(7)
    scheduler.stop()
    print("Scheduler stopped.")

    if results:
        print("\nExecuted messages:")
        for msg in results:
            print(f"  {msg}")

    print("\nRegistered tasks:")
    for task in scheduler.list_tasks():
        print(f"  {task}")


def main():
    parser = argparse.ArgumentParser(
        description="Task Scheduler – schedule Python callables to run at a time or interval."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the built-in demonstration.",
    )
    args = parser.parse_args()

    if args.demo:
        demo()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
