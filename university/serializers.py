from rest_framework import serializers
from .models import *
from django.core.validators import MinLengthValidator


# Serializer for the University model
# Inherits from ModelSerializer to auto-generate fields
class UniversitySerializer(serializers.ModelSerializer):
    class Meta:
        model = University  # Connects this serializer to the University model
        fields = "__all__"  # Exposes all fields in the model


# Serializer for the Course model
class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course  # Connects to the Course model
        fields = "__all__"  # Exposes all fields


# Serializer for the Student model with nested and related fields
class StudentSerializer(serializers.ModelSerializer):

    # Read-only nested representation of the university (used when retrieving data)
    university = UniversitySerializer(read_only=True)

    # Used when creating/updating a student to link to a university by its ID
    university_id = serializers.PrimaryKeyRelatedField(
        queryset=University.objects.all(),  # Accepts any existing university
        source="university",  # Binds to the actual 'university' field in the model
        write_only=True,  # Only used during input (not shown in output)
    )

    # Read-only nested list of enrolled courses (used when retrieving data)
    courses = CourseSerializer(many=True, read_only=True)

    # Used when creating/updating a student to link to multiple courses by their IDs
    course_ids = serializers.PrimaryKeyRelatedField(
        many=True,  # Allows assigning multiple courses
        queryset=Course.objects.all(),  # Accepts any existing courses
        write_only=True,  # Only used during input
        source="courses",  # Binds to the 'courses' many-to-many field in the model
    )
    
    full_name = serializers.CharField(source='name')

    class Meta:
        model = Student  # Connects to the Student model
        # Custom list of fields to expose, including both read and write representations
        fields = [
            "id",  # Student ID
            "full_name",  # Student name
            "university",  # Full nested university object (read-only)
            "university_id",  # ID input for linking university (write-only)
            "courses",  # List of nested course objects (read-only)
            "course_ids",  # List of course IDs (write-only)
        ]
        # user field will be set automatically (e.g. in the view via `perform_create`)
        # So it should not be included in input JSON
        read_only_fields = ["user"]


# Writing summary serializer that uses
# student model serializer and custom fields it's connected to url report
# fields are read_only because it's only reporting and adding only comments
class StudentCustomReportSerializer(serializers.Serializer):
    student = StudentSerializer(read_only=True)
    university = UniversitySerializer(read_only=True)
    total_courses = serializers.IntegerField(read_only=True)
    average_score = serializers.DecimalField(max_digits=5, decimal_places=2)
    # using built-in validators
    user_comment = serializers.CharField(
        validators=[MinLengthValidator(10)], style={"base_template": "textarea.html"}
    )

    # building custom validator
    def validate_average_score(self, value):
        if value > 100:
            raise serializers.ValidationError("Average score cannot be > 100.")
        return value

    # override to_representation
    # usage: when get is called it returns the json plain
    # if we want to modify the representation of it we can use this function
    # overriding it will make data clean and formatted for frontend
    def to_representation(self, instance):
        rep = super().to_representation(instance)
        total = rep.get("total_courses", 0)
        if total == 1:
            rep["total_courses"] = "1 course"
        else:
            rep["total_courses"] = f"{total} Courses"

        return rep
