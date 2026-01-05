from rest_framework import mixins, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly

from .models import Habit
from .permissions import IsOwnerOrReadOnly
from .serializers import HabitSerializer


class HabitPagination(PageNumberPagination):
    page_size = 5


class HabitViewSet(viewsets.ModelViewSet):
    """
    CRUD для привычек текущего пользователя.
    Пагинация по 5 элементов.
    """

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        # Только свои привычки
        return Habit.objects.filter(user=self.request.user).order_by("-id")

    def perform_create(self, serializer):
        # Автоматически устанавливаем пользователя
        serializer.save(user=self.request.user)


class PublicHabitListView(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Список публичных привычек (только чтение, без пагинации или с пагинацией — по желанию).
    Доступно без авторизации.
    """

    queryset = Habit.objects.filter(is_public=True).order_by("-id")
    serializer_class = HabitSerializer
    permission_classes = [AllowAny]
    pagination_class = HabitPagination
