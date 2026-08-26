from rest_framework import serializers
from .models import User
import os


class UserRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True
    )

    role = serializers.CharField(
        read_only=True
    )

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "email",
            "password",
            "role",
            "phone",
            "profile_picture",
        ]

    def validate_profile_picture(self, value):

        if value:

            if value.size > 2 * 1024 * 1024:
                raise serializers.ValidationError(
                    "Image size must be less than 2 MB."
                )

            extension = os.path.splitext(
                value.name
            )[1].lower()

            allowed = [".jpg", ".jpeg", ".png"]

            if extension not in allowed:
                raise serializers.ValidationError(
                    "Only JPG, JPEG and PNG files are allowed."
                )

        return value

    def create(self, validated_data):

        password = validated_data.pop("password")

        user = User(
            role="student",
            **validated_data
        )

        user.set_password(password)

        user.save()

        return user