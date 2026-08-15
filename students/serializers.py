from rest_framework import serializers
from .models import Student
from accounts.models import User
import os


class StudentSerializer(serializers.ModelSerializer):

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
        model = Student
        fields = [
            "id",
            "username",
            "email",
            "phone",
            "profile_picture",
            "roll_number",
            "department",
            "semester",
            "cgpa",
            "teacher",
        ]


class StudentRegistrationSerializer(serializers.ModelSerializer):

    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    phone = serializers.CharField(write_only=True)

    profile_picture = serializers.ImageField(
        write_only=True,
        required=False,
        allow_null=True
    )

    class Meta:
        model = Student
        fields = [
            "id",
            "username",
            "email",
            "password",
            "phone",
            "profile_picture",
            "roll_number",
            "department",
            "semester",
            "cgpa",
            "teacher",
        ]

    def validate_username(self, value):

        if len(value) < 4:
            raise serializers.ValidationError(
                "Username must contain at least 4 characters."
            )

        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "Username already exists."
            )

        return value

    def validate_email(self, value):

        if User.objects.filter(email=value).exists():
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

    def validate_roll_number(self, value):

        if Student.objects.filter(
            roll_number=value
        ).exists():

            raise serializers.ValidationError(
                "Roll number already exists."
            )

        return value

    def validate_department(self, value):

        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "Department name is too short."
            )

        return value

    def validate_semester(self, value):

        if value < 1 or value > 8:
            raise serializers.ValidationError(
                "Semester must be between 1 and 8."
            )

        return value

    def validate_cgpa(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "CGPA cannot be negative."
            )

        if value > 4:
            raise serializers.ValidationError(
                "Maximum CGPA is 4.00."
            )

        return value

    def validate_teacher(self, value):

        if value is not None:
            if not hasattr(value, "user"):
                raise serializers.ValidationError(
                    "Invalid teacher."
                )

        return value

    def validate(self, attrs):

        semester = attrs.get("semester")
        cgpa = attrs.get("cgpa")

        if (
            semester is not None
            and cgpa is not None
            and semester >= 7
            and cgpa < 2
        ):
            raise serializers.ValidationError(
                "CGPA must be at least 2.00 for Semester 7 or above."
            )

        return attrs

    def create(self, validated_data):

        request = self.context.get("request")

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
            role="student"
        )

        user.set_password(password)
        user.save()

        if (
            request is not None
            and request.user.is_authenticated
            and request.user.role == "teacher"
        ):
            # A student created by a teacher always belongs to that teacher,
            # regardless of any teacher value sent in the request.
            try:
                validated_data["teacher"] = (
                    request.user.teacher_profile
                )
            except Exception:
                pass

        student = Student.objects.create(
            user=user,
            **validated_data
        )

        return student


class StudentAdminUpdateSerializer(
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
        model = Student

        fields = [
            "id",
            "username",
            "email",
            "phone",
            "profile_picture",
            "roll_number",
            "department",
            "semester",
            "cgpa",
            "teacher",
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

    def validate_roll_number(self, value):

        if Student.objects.filter(
            roll_number=value
        ).exclude(
            id=self.instance.id
        ).exists():

            raise serializers.ValidationError(
                "Roll number already exists."
            )

        return value

    def validate_department(self, value):

        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "Department name is too short."
            )

        return value

    def validate_semester(self, value):

        if value < 1 or value > 8:
            raise serializers.ValidationError(
                "Semester must be between 1 and 8."
            )

        return value

    def validate_cgpa(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "CGPA cannot be negative."
            )

        if value > 4:
            raise serializers.ValidationError(
                "Maximum CGPA is 4.00."
            )

        return value

    def validate(self, attrs):

        semester = attrs.get(
            "semester",
            self.instance.semester
        )

        cgpa = attrs.get(
            "cgpa",
            self.instance.cgpa
        )

        if semester >= 7 and cgpa < 2:
            raise serializers.ValidationError(
                "CGPA must be at least 2.00 for Semester 7 or above."
            )

        return attrs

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


class StudentSelfUpdateSerializer(
    serializers.ModelSerializer
):

    profile_picture = serializers.ImageField(
        source="user.profile_picture",
        required=False,
        allow_null=True
    )

    class Meta:
        model = Student
        fields = [
            "roll_number",
            "department",
            "semester",
            "cgpa",
            "teacher",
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

    def update(self, instance, validated_data):

        user_data = validated_data.pop(
            "user",
            {}
        )

        user = instance.user

        if "profile_picture" in user_data:

            new_picture = user_data["profile_picture"]

            if user.profile_picture:

                try:
                    user.profile_picture.delete(
                        save=False
                    )
                except Exception:
                    pass

            user.profile_picture = new_picture

            user.save()

        for field, value in validated_data.items():
            setattr(
                instance,
                field,
                value
            )

        instance.save()

        return instance

    def validate_roll_number(self, value):

        qs = Student.objects.filter(
            roll_number=value
        ).exclude(
            id=self.instance.id
        )

        if qs.exists():
            raise serializers.ValidationError(
                "Roll number already exists."
            )

        return value

    def validate_department(self, value):

        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "Department name is too short."
            )

        return value

    def validate_semester(self, value):

        if value < 1 or value > 8:
            raise serializers.ValidationError(
                "Semester must be between 1 and 8."
            )

        return value

    def validate_cgpa(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "CGPA cannot be negative."
            )

        if value > 4:
            raise serializers.ValidationError(
                "Maximum CGPA is 4.00."
            )

        return value

    def validate_teacher(self, value):

        if value is not None and not hasattr(value, "user"):
            raise serializers.ValidationError(
                "Invalid teacher."
            )

        return value

    def validate(self, attrs):

        semester = attrs.get(
            "semester",
            self.instance.semester
        )

        cgpa = attrs.get(
            "cgpa",
            self.instance.cgpa
        )

        if semester >= 7 and cgpa < 2:
            raise serializers.ValidationError(
                "CGPA must be at least 2.00 for Semester 7 or above."
            )

        return attrs
