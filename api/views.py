






from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Book, BorrowRecord
from .serializers import BookSerializer, BorrowRecordSerializer
from django.utils import timezone


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def borrow(self, request, pk=None):
        book = self.get_object()

        if not book.is_available:
            return Response({"error": "This book is not available."}, status=status.HTTP_400_BAD_REQUEST)

        borrow_record = BorrowRecord.objects.create(
            book=book,
            user=request.user
        )
        book.is_available = False
        book.save()

        serializer = BorrowRecordSerializer(borrow_record)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def return_book(self, request, pk=None):
        book = self.get_object()

        try:
            borrow_record = BorrowRecord.objects.filter(
                book=book, user=request.user, returned_at__isnull=True
            ).latest("borrowed_at")
        except BorrowRecord.DoesNotExist:
            return Response({"error": "You haven't borrowed this book."}, status=status.HTTP_400_BAD_REQUEST)

        borrow_record.returned_at = timezone.now()
        borrow_record.save()

        book.is_available = True
        book.save()

        serializer = BorrowRecordSerializer(borrow_record)
        return Response(serializer.data, status=status.HTTP_200_OK)
