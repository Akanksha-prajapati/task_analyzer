from django.test import TestCase
from datetime import date, timedelta

from .scoring import (
    detect_cycles,
    build_blocks_count,
    calculate_score_for_task,
    CircularDependencyError,
)


class ScoringTests(TestCase):
    def test_no_circular_dependency(self):
        tasks = [
            {"dependencies": [1]},
            {"dependencies": []},
        ]
        detect_cycles(tasks)  # should not raise

    def test_circular_dependency_raises(self):
        tasks = [
            {"dependencies": [1]},
            {"dependencies": [0]},
        ]
        with self.assertRaises(CircularDependencyError):
            detect_cycles(tasks)

    def test_score_changes_with_strategy(self):
        today = date.today()
        tasks = [
            {
                "title": "Important long task",
                "due_date": today + timedelta(days=5),
                "estimated_hours": 10,
                "importance": 9,
                "dependencies": [],
            },
        ]
        blocks_count = build_blocks_count(tasks)
        score_fast, _, _ = calculate_score_for_task(
            tasks[0], 0, "fastest_wins", blocks_count, today=today
        )
        score_impact, _, _ = calculate_score_for_task(
            tasks[0], 0, "high_impact", blocks_count, today=today
        )
        self.assertGreater(score_impact, score_fast)
