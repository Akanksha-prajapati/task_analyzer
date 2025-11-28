from django.urls import path
from .views import AnalyzeTasksAPIView, SuggestTasksAPIView, TaskCreateAPIView

urlpatterns = [
    path("", TaskCreateAPIView.as_view(), name="task-create"),
    path("analyze/", AnalyzeTasksAPIView.as_view(), name="task-analyze"),
    path("suggest/", SuggestTasksAPIView.as_view(), name="task-suggest"),
]
