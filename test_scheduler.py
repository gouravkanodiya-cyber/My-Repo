"""Tests for the Task Scheduler project."""

import time
from datetime import datetime, timedelta

import pytest

from task import Task
from scheduler import TaskScheduler


# ---------------------------------------------------------------------------
# Task tests
# ---------------------------------------------------------------------------

class TestTask:
    def test_task_has_unique_id(self):
        t1 = Task("t1", lambda: None)
        t2 = Task("t2", lambda: None)
        assert t1.id != t2.id

    def test_one_time_task_is_due_after_scheduled_time(self):
        past = datetime.now() - timedelta(seconds=1)
        task = Task("one-time", lambda: None, scheduled_time=past)
        assert task.is_due()

    def test_one_time_task_not_due_before_scheduled_time(self):
        future = datetime.now() + timedelta(hours=1)
        task = Task("future", lambda: None, scheduled_time=future)
        assert not task.is_due()

    def test_one_time_task_not_due_after_it_ran(self):
        past = datetime.now() - timedelta(seconds=1)
        task = Task("ran", lambda: None, scheduled_time=past)
        task.run()
        assert not task.is_due()

    def test_repeating_task_is_due_immediately_on_first_check(self):
        task = Task("repeating", lambda: None, interval_seconds=60)
        assert task.is_due()

    def test_repeating_task_not_due_right_after_run(self):
        task = Task("repeating", lambda: None, interval_seconds=60)
        task.run()
        assert not task.is_due()

    def test_disabled_task_is_never_due(self):
        past = datetime.now() - timedelta(seconds=1)
        task = Task("disabled", lambda: None, scheduled_time=past)
        task.enabled = False
        assert not task.is_due()

    def test_run_executes_action(self):
        called = []
        task = Task("exec", lambda: called.append(1))
        task.run()
        assert called == [1]

    def test_run_updates_last_run(self):
        task = Task("ts", lambda: None, interval_seconds=5)
        assert task.last_run is None
        task.run()
        assert task.last_run is not None


# ---------------------------------------------------------------------------
# Scheduler tests
# ---------------------------------------------------------------------------

class TestTaskScheduler:
    def test_add_and_list_tasks(self):
        scheduler = TaskScheduler()
        task = Task("t", lambda: None)
        scheduler.add_task(task)
        assert task in scheduler.list_tasks()

    def test_remove_task(self):
        scheduler = TaskScheduler()
        task = Task("t", lambda: None)
        scheduler.add_task(task)
        assert scheduler.remove_task(task.id) is True
        assert task not in scheduler.list_tasks()

    def test_remove_nonexistent_task(self):
        scheduler = TaskScheduler()
        assert scheduler.remove_task("nonexistent") is False

    def test_get_task(self):
        scheduler = TaskScheduler()
        task = Task("t", lambda: None)
        scheduler.add_task(task)
        assert scheduler.get_task(task.id) is task

    def test_enable_disable_task(self):
        scheduler = TaskScheduler()
        task = Task("t", lambda: None)
        scheduler.add_task(task)
        scheduler.disable_task(task.id)
        assert not task.enabled
        scheduler.enable_task(task.id)
        assert task.enabled

    def test_run_pending_executes_due_task(self):
        scheduler = TaskScheduler()
        called = []
        past = datetime.now() - timedelta(seconds=1)
        task = Task("due", lambda: called.append(1), scheduled_time=past)
        scheduler.add_task(task)
        scheduler.run_pending()
        assert called == [1]

    def test_run_pending_skips_future_task(self):
        scheduler = TaskScheduler()
        called = []
        future = datetime.now() + timedelta(hours=1)
        task = Task("future", lambda: called.append(1), scheduled_time=future)
        scheduler.add_task(task)
        scheduler.run_pending()
        assert called == []

    def test_background_thread_runs_tasks(self):
        scheduler = TaskScheduler(poll_interval=0.05)
        called = []
        task = Task("bg", lambda: called.append(1), interval_seconds=0.1)
        scheduler.add_task(task)
        scheduler.start()
        time.sleep(1.0)
        scheduler.stop()
        assert len(called) >= 5

    def test_stop_is_idempotent(self):
        scheduler = TaskScheduler(poll_interval=0.1)
        scheduler.start()
        scheduler.stop()
        scheduler.stop()  # should not raise

    def test_error_in_task_does_not_crash_scheduler(self):
        scheduler = TaskScheduler()

        def bad():
            raise RuntimeError("boom")

        task = Task("bad", bad, interval_seconds=0)
        scheduler.add_task(task)
        scheduler.run_pending()  # should not raise
