from rest_framework import serializers
from .models import Record

class RecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = Record
        fields = ['id', 'type', 'amount', 'category', 'note', 'date']
        read_only_fields = ['id']

class UserSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(max_length=150)

class AuthTokenSerializer(serializers.Serializer):
    token = serializers.CharField()
    user = UserSerializer()