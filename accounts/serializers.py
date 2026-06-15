from rest_framework import serializers
from .models import CustomUser


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ["email", "username", "password", "role", "phone"]

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            email=validated_data["email"],
            username=validated_data.get("username", ""),
            password=validated_data["password"],
            role=validated_data.get("role", CustomUser.Role.JOBSEEKER),
            phone=validated_data.get("phone", ""),
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    username = serializers.CharField(required=False)
    role = serializers.CharField(required=False)
    phone = serializers.CharField(required=False)

    class Meta:
        model = CustomUser
        fields = ["id", "email", "username", "role", "phone", "avatar"]
        read_only_fields = ["id", "email"]
