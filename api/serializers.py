
from rest_framework import serializers
from .models import Book, BorrowRecord
from .models import *
class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = "__all__"


class BorrowRecordSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)

    class Meta:
        model = BorrowRecord
        fields = ["id", "book", "borrowed_at", "returned_at"]
        depth = 1 