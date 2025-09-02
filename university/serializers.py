from rest_framework import serializers
from django.core.validators import MinLengthValidator
from .models import University, Course, Student


# Serializer for the University model
class UniversitySerializer(serializers.ModelSerializer):
    students_count = serializers.SerializerMethodField()
    
    class Meta:
        model = University
        fields = ['id', 'name', 'established_year', 'website', 'students_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_students_count(self, obj):
        return obj.students.count()


# Serializer for the Course model
class CourseSerializer(serializers.ModelSerializer):
    enrolled_students_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = ['id', 'title', 'code', 'description', 'credits', 'enrolled_students_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_enrolled_students_count(self, obj):
        return obj.enrolled_students.count()


# Serializer for the Student model with nested and related fields
class StudentSerializer(serializers.ModelSerializer):
    # Read-only nested representation of the university (used when retrieving data)
    university = UniversitySerializer(read_only=True)

    # Used when creating/updating a student to link to a university by its ID
    university_id = serializers.PrimaryKeyRelatedField(
        queryset=University.objects.all(),
        source="university",
        write_only=True,
        help_text="ID of the university to enroll the student in"
    )

    # Read-only nested list of enrolled courses (used when retrieving data)
    courses = CourseSerializer(many=True, read_only=True)

    # Used when creating/updating a student to link to multiple courses by their IDs
    course_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Course.objects.all(),
        write_only=True,
        source="courses",
        required=False,
        help_text="List of course IDs to enroll the student in"
    )

    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "id",
            "first_name",
            "last_name", 
            "full_name",
            "student_id",
            "enrollment_date",
            "university",
            "university_id",
            "courses",
            "course_ids",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["user", "student_id", "enrollment_date", "created_at", "updated_at"]
    
    def get_full_name(self, obj):
        return obj.full_name
    
    def validate_first_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("First name must be at least 2 characters long.")
        return value.strip().title()
    
    def validate_last_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Last name must be at least 2 characters long.")
        return value.strip().title()


# Custom serializer for student reports
class StudentCustomReportSerializer(serializers.Serializer):
    student = StudentSerializer(read_only=True)
    university = UniversitySerializer(read_only=True)
    total_courses = serializers.IntegerField(read_only=True)
    average_score = serializers.DecimalField(
        max_digits=5, 
        decimal_places=2,
        read_only=True
    )
    user_comment = serializers.CharField(
        validators=[MinLengthValidator(10)],
        style={"base_template": "textarea.html"},
        required=False,
        allow_blank=True,
        help_text="Optional comment about the student (minimum 10 characters)"
    )

    def validate_average_score(self, value):
        if value < 0:
            raise serializers.ValidationError("Average score cannot be negative.")
        if value > 100:
            raise serializers.ValidationError("Average score cannot be greater than 100.")
        return value

    def validate_user_comment(self, value):
        if value and len(value.strip()) < 10:
            raise serializers.ValidationError("Comment must be at least 10 characters long.")
        return value.strip() if value else ""

    def to_representation(self, instance):
        """Customize the output representation"""
        rep = super().to_representation(instance)
        total = rep.get("total_courses", 0)
        
        # Format course count
        if total == 0:
            rep["total_courses_display"] = "No courses enrolled"
        elif total == 1:
            rep["total_courses_display"] = "1 course"
        else:
            rep["total_courses_display"] = f"{total} courses"
        
        # Format average score
        if rep.get("average_score"):
            rep["average_score_display"] = f"{rep['average_score']}%"
        
        return rep
