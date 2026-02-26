# Task Scheduler

A lightweight Python task scheduler that lets you run callables once at a specific time or repeatedly at a fixed interval — all in a background thread.

## Features

- **One-time tasks** – schedule a callable to run at a specific `datetime`.
- **Repeating tasks** – run a callable every N seconds.
- **Enable / disable** tasks without removing them.
- **Thread-safe** – the scheduler runs in a daemon background thread.
- **Error-resilient** – exceptions inside a task are caught and printed; the scheduler keeps running.

## Project structure

```
task.py          # Task model
scheduler.py     # TaskScheduler class
main.py          # CLI entry point / demo
test_scheduler.py# pytest test suite
```

## Quick start

```python
from datetime import datetime, timedelta
from task import Task
from scheduler import TaskScheduler

scheduler = TaskScheduler(poll_interval=1)

# One-time task
scheduler.add_task(Task("Hello", lambda: print("Hello!"), scheduled_time=datetime.now()))

# Repeating task (every 10 seconds)
scheduler.add_task(Task("Heartbeat", lambda: print("❤"), interval_seconds=10))

scheduler.start()
# … your application runs here …
scheduler.stop()
```

## CLI demo

```bash
python main.py --demo
```

## Running tests

```bash
pytest test_scheduler.py -v
```