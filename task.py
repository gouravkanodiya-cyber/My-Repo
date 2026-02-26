"""Task model for the task scheduler."""

import uuid
from datetime import datetime


class Task:
    """Represents a scheduled task."""

    def __init__(self, name, action, scheduled_time=None, interval_seconds=None):
        """
        Initialize a Task.

        :param name: Human-readable name for the task.
        :param action: Callable to execute when the task runs.
        :param scheduled_time: datetime when the task should run (one-time).
        :param interval_seconds: If set, task repeats every N seconds.
        """
        self.id = str(uuid.uuid4())
        self.name = name
        self.action = action
        self.scheduled_time = scheduled_time
        self.interval_seconds = interval_seconds
        self.last_run = None
        self.enabled = True

    def is_due(self, now=None):
        """Return True if the task is due to run at the given time."""
        if not self.enabled:
            return False
        now = now or datetime.now()
        if self.interval_seconds is not None:
            if self.last_run is None:
                return True
            return (now - self.last_run).total_seconds() >= self.interval_seconds
        if self.scheduled_time is not None:
            return now >= self.scheduled_time and self.last_run is None
        return False

    def run(self):
        """Execute the task action and record the run time."""
        self.last_run = datetime.now()
        self.action()

    def __repr__(self):
        return (
            f"Task(id={self.id!r}, name={self.name!r}, "
            f"scheduled_time={self.scheduled_time!r}, "
            f"interval_seconds={self.interval_seconds!r}, "
            f"enabled={self.enabled!r})"
        )
