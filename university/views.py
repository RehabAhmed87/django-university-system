# viewsets: for automatic CRUD API views, status: for HTTP response codes like 200, 400, 404, etc.
from rest_framework import viewsets, status

# action: lets you add custom endpoints (like /students/<id>/report/) inside a ViewSet
from rest_framework.decorators import action

# Response: used to return custom HTTP responses from API views with data and status codes
from rest_framework.response import Response

# import your Student model to query and manipulate student data
from .models import Student

# import your StudentSerializer to convert model instances to JSON and validate input
from .serializers import StudentSerializer, StudentCustomReportSerializer

# custom permission to ensure only the owner can access their data
from .permissions import IsOwner

# built-in permission class to require authentication for accessing the view
from rest_framework.permissions import IsAuthenticated


# ViewSet for handling CRUD operations on Student model
class StudentViewSet(viewsets.ModelViewSet):
    # Define the base queryset — gets overridden by get_queryset() for filtering
    queryset = Student.objects.all()

    # Use the StudentSerializer to convert model instances to/from JSON
    serializer_class = StudentSerializer

    # Require authentication and ownership permission for all actions
    permission_classes = [IsAuthenticated, IsOwner]
    # authentication_classes can be added explicitly if you need to override default settings

    # This method ensures that users only see their own Student objects
    def get_queryset(self):
        # Return only the students created by the currently logged-in user
        return Student.objects.filter(user=self.request.user)

    # This method is called when creating a new Student object
    # It sets the user field automatically to the logged-in user
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    #  @action ->This comes from rest_framework.decorators.action.
    # It lets you add custom endpoints to a ViewSet class beyond the default list, create, retrieve
    # detail true -> to allow api/<id>/report to add id part
    #  methods -> which methods to override
    # url path -> report is the suffix for url
    @action(detail=True, methods=["get", "post"], url_path="report")
    # self->The ViewSet instance
    # request -> http request
    # pk -> the primary key which we got here from the id from url
    def student_report(self, request, pk=None):
        # fetch object based on pk and DRF checks for permission first
        student = self.get_object()
        # counts courses for this student
        total_courses = student.courses.count()
        average_score = 88.75  # hardcoded for now

        if request.method == "POST":
            serializer = StudentCustomReportSerializer(data=request.data)
            # if serialzer data is valid
            if serializer.is_valid():
                # it's moved by DRF into dictionary validated_data
                # now we can get the user comment from it in cleaner way
                # and now the comment is optional it's avoiding KeyError is comment is missing
                comment = serializer.validated_data.get("user_comment", "")
                return Response(
                    {
                        "message": "Comment received",
                        "student_id": student.id,
                        "comment": comment,
                    },
                    status=status.HTTP_200_OK,
                )
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        elif request.method == "GET":
            serializer = StudentCustomReportSerializer(
                {
                    "student": student,
                    "university": student.university,
                    "total_courses": total_courses,
                    "average_score": average_score,
                    #to avoid empty string for comment
                    "user_comment": request.query_params.get("user_comment", ""),
                }
            )
            return Response(serializer.data)
        return Response(
            {"detail": "Method not allowed."}, status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
