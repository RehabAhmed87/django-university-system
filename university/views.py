import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Student, University, Course
from .serializers import (
    StudentSerializer, 
    StudentCustomReportSerializer,
    UniversitySerializer,
    CourseSerializer
)
from .permissions import IsOwner
from rest_framework.permissions import IsAuthenticated

logger = logging.getLogger(__name__)


class UniversityViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for listing and retrieving universities"""
    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = University.objects.all()
        name = self.request.query_params.get('name', None)
        if name is not None:
            queryset = queryset.filter(name__icontains=name)
        return queryset


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for listing and retrieving courses"""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Course.objects.all()
        title = self.request.query_params.get('title', None)
        code = self.request.query_params.get('code', None)
        
        if title is not None:
            queryset = queryset.filter(title__icontains=title)
        if code is not None:
            queryset = queryset.filter(code__icontains=code)
            
        return queryset


class StudentViewSet(viewsets.ModelViewSet):
    """ViewSet for handling CRUD operations on Student model"""
    queryset = Student.objects.select_related('university', 'user').prefetch_related('courses')
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        """Return only the students created by the currently logged-in user"""
        return Student.objects.filter(user=self.request.user).select_related(
            'university', 'user'
        ).prefetch_related('courses')

    def perform_create(self, serializer):
        """Set the user field automatically to the logged-in user"""
        try:
            with transaction.atomic():
                serializer.save(user=self.request.user)
                logger.info(f"Student created by user {self.request.user.username}")
        except ValidationError as e:
            logger.error(f"Validation error creating student: {e}")
            raise
        except Exception as e:
            logger.error(f"Error creating student: {e}")
            raise

    def perform_update(self, serializer):
        """Handle student updates with logging"""
        try:
            with transaction.atomic():
                serializer.save()
                logger.info(f"Student {serializer.instance.id} updated by user {self.request.user.username}")
        except ValidationError as e:
            logger.error(f"Validation error updating student: {e}")
            raise
        except Exception as e:
            logger.error(f"Error updating student: {e}")
            raise

    def perform_destroy(self, instance):
        """Handle student deletion with logging"""
        try:
            student_id = instance.id
            instance.delete()
            logger.info(f"Student {student_id} deleted by user {self.request.user.username}")
        except Exception as e:
            logger.error(f"Error deleting student: {e}")
            raise

    @action(detail=True, methods=["get", "post"], url_path="report")
    def student_report(self, request, pk=None):
        """
        Custom endpoint for generating student reports
        GET: Retrieve student report data
        POST: Submit comment for student report
        """
        try:
            student = self.get_object()
            total_courses = student.courses.count()
            # TODO: Replace with actual grade calculation logic
            average_score = 88.75

            if request.method == "POST":
                serializer = StudentCustomReportSerializer(data=request.data)
                if serializer.is_valid():
                    comment = serializer.validated_data.get("user_comment", "")
                    
                    # Here you could save the comment to a database model
                    # For now, we just return it in the response
                    
                    logger.info(f"Comment received for student {student.id} by user {request.user.username}")
                    return Response(
                        {
                            "message": "Comment received successfully",
                            "student_id": student.id,
                            "student_name": student.full_name,
                            "comment": comment,
                            "timestamp": timezone.now().isoformat(),
                        },
                        status=status.HTTP_200_OK,
                    )
                else:
                    return Response(
                        {"errors": serializer.errors}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )

            elif request.method == "GET":
                report_data = {
                    "student": student,
                    "university": student.university,
                    "total_courses": total_courses,
                    "average_score": average_score,
                    "user_comment": request.query_params.get("user_comment", ""),
                }
                
                serializer = StudentCustomReportSerializer(report_data)
                return Response(serializer.data, status=status.HTTP_200_OK)

        except Student.DoesNotExist:
            return Response(
                {"error": "Student not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error in student_report: {e}")
            return Response(
                {"error": "An unexpected error occurred"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=["get"])
    def my_statistics(self, request):
        """Get statistics for the current user's students"""
        try:
            students = self.get_queryset()
            total_students = students.count()
            
            if total_students == 0:
                return Response({
                    "message": "No students found",
                    "total_students": 0,
                })
            
            # Calculate statistics
            universities = set(student.university.name for student in students)
            total_courses_enrolled = sum(student.courses.count() for student in students)
            avg_courses_per_student = total_courses_enrolled / total_students if total_students > 0 else 0
            
            statistics = {
                "total_students": total_students,
                "total_universities": len(universities),
                "universities": list(universities),
                "total_courses_enrolled": total_courses_enrolled,
                "average_courses_per_student": round(avg_courses_per_student, 2),
            }
            
            return Response(statistics, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error calculating statistics: {e}")
            return Response(
                {"error": "Error calculating statistics"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
