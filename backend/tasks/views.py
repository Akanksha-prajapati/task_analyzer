from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics

from .models import Task
from .serializers import TaskInputSerializer, TaskModelSerializer
from .scoring import (
    detect_cycles,
    build_blocks_count,
    calculate_score_for_task,
    CircularDependencyError,
)


class TaskCreateAPIView(generics.CreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskModelSerializer


class AnalyzeTasksAPIView(APIView):
    def post(self, request, *args, **kwargs):
        data = request.data

        if isinstance(data, list):
            tasks_raw = data
            strategy = "smart_balance"
        else:
            tasks_raw = data.get("tasks", [])
            strategy = data.get("strategy", "smart_balance")

        serializer = TaskInputSerializer(data=tasks_raw, many=True)
        serializer.is_valid(raise_exception=True)
        tasks = serializer.validated_data

        try:
            detect_cycles(tasks)
        except CircularDependencyError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        blocks_count = build_blocks_count(tasks)

        enriched = []
        for idx, task in enumerate(tasks):
            score, band, explanation = calculate_score_for_task(
                task, idx, strategy, blocks_count
            )
            enriched.append(
                {
                    "index": idx,
                    "title": task["title"],
                    "due_date": task["due_date"].isoformat(),
                    "estimated_hours": task["estimated_hours"],
                    "importance": task["importance"],
                    "dependencies": task.get("dependencies", []),
                    "score": score,
                    "priority_band": band,
                    "strategy": strategy,
                    "explanation": explanation,
                }
            )

        enriched.sort(key=lambda x: x["score"], reverse=True)
        return Response(enriched, status=status.HTTP_200_OK)


class SuggestTasksAPIView(APIView):
    def get(self, request, *args, **kwargs):
        strategy = request.query_params.get("strategy", "smart_balance")
        qs = Task.objects.all().order_by("due_date")

        if not qs.exists():
            return Response(
                {"detail": "No tasks stored. Use /api/tasks/ POST or admin to add."},
                status=status.HTTP_200_OK,
            )

        tasks_list = []
        for t in qs:
            tasks_list.append(
                {
                    "title": t.title,
                    "due_date": t.due_date,
                    "estimated_hours": t.estimated_hours,
                    "importance": t.importance,
                    "dependencies": t.dependencies or [],
                }
            )

        try:
            detect_cycles(tasks_list)
        except CircularDependencyError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        blocks_count = build_blocks_count(tasks_list)

        scored = []
        for idx, task in enumerate(tasks_list):
            score, band, explanation = calculate_score_for_task(
                task, idx, strategy, blocks_count
            )
            scored.append(
                {
                    "title": task["title"],
                    "due_date": task["due_date"].isoformat(),
                    "estimated_hours": task["estimated_hours"],
                    "importance": task["importance"],
                    "score": score,
                    "priority_band": band,
                    "strategy": strategy,
                    "explanation": explanation,
                }
            )

        scored.sort(key=lambda x: x["score"], reverse=True)
        top3 = scored[:3]

        return Response(top3, status=status.HTTP_200_OK)
