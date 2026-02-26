"""Task scheduler that manages and executes scheduled tasks."""

import threading
import time
from datetime import datetime


class TaskScheduler:
    """Schedules and runs tasks either once at a specific time or at a fixed interval."""

    def __init__(self, poll_interval=1, error_handler=None):
        """
        Initialize the TaskScheduler.

        :param poll_interval: How often (in seconds) the scheduler checks for due tasks.
        :param error_handler: Optional callable(task, exc) invoked when a task raises.
                              If None, errors are printed to stdout.
        """
        self._tasks = {}
        self._lock = threading.Lock()
        self._poll_interval = poll_interval
        self._error_handler = error_handler
        self._running = False
        self._thread = None

    # ------------------------------------------------------------------
    # Task management
    # ------------------------------------------------------------------

    def add_task(self, task):
        """Add a task to the scheduler. Returns the task id."""
        with self._lock:
            self._tasks[task.id] = task
        return task.id

    def remove_task(self, task_id):
        """Remove a task by its id. Returns True if removed, False if not found."""
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                return True
        return False

    def get_task(self, task_id):
        """Return the task with the given id, or None."""
        with self._lock:
            return self._tasks.get(task_id)

    def list_tasks(self):
        """Return a list of all registered tasks."""
        with self._lock:
            return list(self._tasks.values())

    def enable_task(self, task_id):
        """Enable a previously disabled task."""
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.enabled = True
                return True
        return False

    def disable_task(self, task_id):
        """Disable a task without removing it."""
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.enabled = False
                return True
        return False

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def run_pending(self):
        """Check all tasks and run any that are due. Called once per poll cycle."""
        now = datetime.now()
        with self._lock:
            tasks = list(self._tasks.values())
        for task in tasks:
            if task.is_due(now):
                try:
                    task.run()
                except Exception as exc:  # pylint: disable=broad-except
                    if self._error_handler:
                        self._error_handler(task, exc)
                    else:
                        print(f"[TaskScheduler] Error in task '{task.name}': {exc}")

    def start(self):
        """Start the scheduler in a background thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the background scheduler thread."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=self._poll_interval + 1)
            self._thread = None

    def _loop(self):
        while self._running:
            self.run_pending()
            time.sleep(self._poll_interval)
