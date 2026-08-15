from rest_framework import serializers
from .models import Teacher
from accounts.models import User
import os


# =========================================================
# TEACHER SERIALIZER
# Used for displaying teacher information
# =========================================================

class TeacherSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    phone = serializers.CharField(
        source="user.phone",
        read_only=True
    )

    profile_picture = serializers.ImageField(
        source="user.profile_picture",
        read_only=True
    )

    class Meta:
        model = Teacher

        fields = [
            "id",
            "username",
            "email",
            "phone",
            "profile_picture",
            "subject",
            "salary",
            "experience",
        ]


# =========================================================
# TEACHER REGISTRATION
# POST /api/teachers/register/
# =========================================================

class TeacherRegistrationSerializer(
    serializers.ModelSerializer
):

    username = serializers.CharField(
        write_only=True
    )

    email = serializers.EmailField(
        write_only=True
    )

    password = serializers.CharField(
        write_only=True
    )

    phone = serializers.CharField(
        write_only=True
    )

    profile_picture = serializers.ImageField(
        write_only=True,
        required=False,
        allow_null=True
    )

    class Meta:
        model = Teacher

        fields = [
            "username",
            "email",
            "password",
            "phone",
            "profile_picture",
            "subject",
            "salary",
            "experience",
        ]

    def validate_username(self, value):

        if len(value) < 4:
            raise serializers.ValidationError(
                "Username must contain at least 4 characters."
            )

        if User.objects.filter(
            username=value
        ).exists():

            raise serializers.ValidationError(
                "Username already exists."
            )

        return value

    def validate_email(self, value):

        if User.objects.filter(
            email=value
        ).exists():

            raise serializers.ValidationError(
                "Email already exists."
            )

        return value

    def validate_phone(self, value):

        if len(value) != 11:
            raise serializers.ValidationError(
                "Phone number must contain exactly 11 digits."
            )

        if not value.startswith("03"):
            raise serializers.ValidationError(
                "Phone number must start with 03."
            )

        if not value.isdigit():
            raise serializers.ValidationError(
                "Phone number must contain only digits."
            )

        return value

    def validate_password(self, value):

        if len(value) < 8:
            raise serializers.ValidationError(
                "Password must contain at least 8 characters."
            )

        return value

    def validate_experience(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Experience cannot be negative."
            )

        return value

    def validate_salary(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Salary cannot be negative."
            )

        return value

    def validate_subject(self, value):

        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                "Subject name is too short."
            )

        return value

    def create(self, validated_data):

        username = validated_data.pop("username")
        email = validated_data.pop("email")
        password = validated_data.pop("password")
        phone = validated_data.pop("phone")

        profile_picture = validated_data.pop(
            "profile_picture",
            None
        )

        user = User.objects.create(
            username=username,
            email=email,
            phone=phone,
            profile_picture=profile_picture,
            role="teacher"
        )

        user.set_password(password)
        user.save()

        teacher = Teacher.objects.create(
            user=user,
            **validated_data
        )

        return teacher


# =========================================================
# ADMIN UPDATE TEACHER
# PATCH /api/teachers/<id>/
# =========================================================

class TeacherAdminUpdateSerializer(
    serializers.ModelSerializer
):

    username = serializers.CharField(
        source="user.username",
        required=False
    )

    email = serializers.EmailField(
        source="user.email",
        required=False
    )

    phone = serializers.CharField(
        source="user.phone",
        required=False,
        allow_blank=True
    )

    profile_picture = serializers.ImageField(
        source="user.profile_picture",
        required=False,
        allow_null=True
    )

    class Meta:
        model = Teacher

        fields = [
            "id",
            "username",
            "email",
            "phone",
            "profile_picture",
            "subject",
            "salary",
            "experience",
        ]

    def validate_username(self, value):

        current_user = self.instance.user

        if User.objects.filter(
            username=value
        ).exclude(
            id=current_user.id
        ).exists():

            raise serializers.ValidationError(
                "Username already exists."
            )

        return value

    def validate_email(self, value):

        current_user = self.instance.user

        if User.objects.filter(
            email=value
        ).exclude(
            id=current_user.id
        ).exists():

            raise serializers.ValidationError(
                "Email already exists."
            )

        return value

    def validate_phone(self, value):

        if value:

            if len(value) != 11:
                raise serializers.ValidationError(
                    "Phone number must contain exactly 11 digits."
                )

            if not value.startswith("03"):
                raise serializers.ValidationError(
                    "Phone number must start with 03."
                )

            if not value.isdigit():
                raise serializers.ValidationError(
                    "Phone number must contain only digits."
                )

        return value

    def validate_subject(self, value):

        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                "Subject name is too short."
            )

        return value

    def validate_experience(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Experience cannot be negative."
            )

        return value

    def validate_salary(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Salary cannot be negative."
            )

        return value

    def update(self, instance, validated_data):

        user_data = validated_data.pop(
            "user",
            {}
        )

        user = instance.user

        if "username" in user_data:
            user.username = user_data["username"]

        if "email" in user_data:
            user.email = user_data["email"]

        if "phone" in user_data:
            user.phone = user_data["phone"]

        if "profile_picture" in user_data:

            if user.profile_picture:

                try:
                    user.profile_picture.delete(
                        save=False
                    )
                except Exception:
                    pass

            user.profile_picture = user_data[
                "profile_picture"
            ]

        user.save()

        for field, value in validated_data.items():
            setattr(
                instance,
                field,
                value
            )

        instance.save()

        return instance


# =========================================================
# TEACHER SELF UPDATE
# PATCH /api/teachers/me/
# =========================================================

class TeacherSelfUpdateSerializer(
    serializers.ModelSerializer
):

    username = serializers.CharField(
        source="user.username",
        required=False
    )

    email = serializers.EmailField(
        source="user.email",
        required=False
    )

    phone = serializers.CharField(
        source="user.phone",
        required=False,
        allow_blank=True
    )

    profile_picture = serializers.ImageField(
        source="user.profile_picture",
        required=False,
        allow_null=True
    )

    class Meta:
        model = Teacher

        fields = [
            "username",
            "email",
            "phone",
            "profile_picture",
            "subject",
        ]

    def validate_username(self, value):

        current_user = self.instance.user

        if User.objects.filter(
            username=value
        ).exclude(
            id=current_user.id
        ).exists():

            raise serializers.ValidationError(
                "Username already exists."
            )

        return value

    def validate_email(self, value):

        current_user = self.instance.user

        if User.objects.filter(
            email=value
        ).exclude(
            id=current_user.id
        ).exists():

            raise serializers.ValidationError(
                "Email already exists."
            )

        return value

    def validate_phone(self, value):

        if value:

            if len(value) != 11:
                raise serializers.ValidationError(
                    "Phone number must contain exactly 11 digits."
                )

            if not value.startswith("03"):
                raise serializers.ValidationError(
                    "Phone number must start with 03."
                )

            if not value.isdigit():
                raise serializers.ValidationError(
                    "Phone number must contain only digits."
                )

        return value

    def validate_subject(self, value):

        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                "Subject name is too short."
            )

        return value

    def validate_profile_picture(self, value):

        if value:

            if value.size > 2 * 1024 * 1024:

                raise serializers.ValidationError(
                    "Image size must be less than 2 MB."
                )

            extension = os.path.splitext(
                value.name
            )[1].lower()

            allowed = [
                ".jpg",
                ".jpeg",
                ".png"
            ]

            if extension not in allowed:

                raise serializers.ValidationError(
                    "Only JPG, JPEG and PNG files are allowed."
                )

        return value

    def update(self, instance, validated_data):

        user_data = validated_data.pop(
            "user",
            {}
        )

        user = instance.user

        if "username" in user_data:
            user.username = user_data["username"]

        if "email" in user_data:
            user.email = user_data["email"]

        if "phone" in user_data:
            user.phone = user_data["phone"]

        if "profile_picture" in user_data:

            if user.profile_picture:

                try:
                    user.profile_picture.delete(
                        save=False
                    )
                except Exception:
                    pass

            user.profile_picture = user_data[
                "profile_picture"
            ]

        user.save()

        if "subject" in validated_data:
            instance.subject = validated_data["subject"]

        instance.save()

        return instance