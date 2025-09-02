from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import University, Course, Student


class ModelTestCase(TestCase):
    """Test cases for model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.university = University.objects.create(
            name='Test University',
            established_year=1990,
            website='https://test-university.edu'
        )
        self.course = Course.objects.create(
            title='Computer Science 101',
            code='CS101',
            description='Introduction to Computer Science',
            credits=3
        )
    
    def test_university_creation(self):
        """Test university model creation and string representation"""
        self.assertEqual(str(self.university), 'Test University')
        self.assertEqual(self.university.established_year, 1990)
    
    def test_course_creation(self):
        """Test course model creation and string representation"""
        self.assertEqual(str(self.course), 'CS101 - Computer Science 101')
        self.assertEqual(self.course.credits, 3)
    
    def test_student_creation(self):
        """Test student model creation and relationships"""
        student = Student.objects.create(
            first_name='John',
            last_name='Doe',
            user=self.user,
            university=self.university
        )
        student.courses.add(self.course)
        
        self.assertEqual(str(student), 'John Doe')
        self.assertEqual(student.full_name, 'John Doe')
        self.assertEqual(student.university, self.university)
        self.assertIn(self.course, student.courses.all())
        self.assertTrue(student.student_id)  # Should auto-generate
    
    def test_university_uniqueness(self):
        """Test that university names must be unique"""
        with self.assertRaises(Exception):
            University.objects.create(
                name='Test University',  # Duplicate name
                established_year=2000
            )


class APITestCase(APITestCase):
    """Test cases for API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='apiuser',
            email='api@example.com',
            password='apipass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com', 
            password='otherpass123'
        )
        
        self.university = University.objects.create(
            name='API Test University',
            established_year=1995
        )
        self.course = Course.objects.create(
            title='API Testing 101',
            code='API101',
            credits=4
        )
        
        # Create JWT token for authentication
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
    
    def test_create_student(self):
        """Test creating a student via API"""
        url = reverse('student-list')
        data = {
            'first_name': 'API',
            'last_name': 'Student',
            'university_id': self.university.id,
            'course_ids': [self.course.id]
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Student.objects.count(), 1)
        
        student = Student.objects.first()
        self.assertEqual(student.first_name, 'API')
        self.assertEqual(student.user, self.user)
    
    def test_list_students_filtered_by_user(self):
        """Test that users only see their own students"""
        # Create student for main user
        Student.objects.create(
            first_name='User1',
            last_name='Student',
            user=self.user,
            university=self.university
        )
        
        # Create student for other user
        Student.objects.create(
            first_name='User2',
            last_name='Student',
            user=self.other_user,
            university=self.university
        )
        
        url = reverse('student-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['first_name'], 'User1')
    
    def test_student_report_endpoint(self):
        """Test the custom student report endpoint"""
        student = Student.objects.create(
            first_name='Report',
            last_name='Student',
            user=self.user,
            university=self.university
        )
        student.courses.add(self.course)
        
        url = reverse('student-student-report', kwargs={'pk': student.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('student', response.data)
        self.assertIn('total_courses', response.data)
        self.assertEqual(response.data['total_courses'], 1)
    
    def test_statistics_endpoint(self):
        """Test the user statistics endpoint"""
        Student.objects.create(
            first_name='Stats',
            last_name='Student1',
            user=self.user,
            university=self.university
        )
        Student.objects.create(
            first_name='Stats',
            last_name='Student2',
            user=self.user,
            university=self.university
        )
        
        url = reverse('student-my-statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_students'], 2)
    
    def test_unauthorized_access(self):
        """Test that unauthorized requests are rejected"""
        self.client.credentials()  # Remove authentication
        
        url = reverse('student-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_university_list(self):
        """Test university listing endpoint"""
        url = reverse('university-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_course_list(self):
        """Test course listing endpoint"""
        url = reverse('course-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)


class SerializerTestCase(TestCase):
    """Test cases for serializers"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='serializeruser',
            password='pass123'
        )
        self.university = University.objects.create(name='Serializer University')
        self.course = Course.objects.create(title='Test Course', code='TEST101')
    
    def test_student_serializer_validation(self):
        """Test student serializer validation"""
        from .serializers import StudentSerializer
        
        # Test valid data
        data = {
            'first_name': 'Valid',
            'last_name': 'Student',
            'university_id': self.university.id,
            'course_ids': [self.course.id]
        }
        
        serializer = StudentSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        
        # Test invalid data (short name)
        invalid_data = {
            'first_name': 'A',  # Too short
            'last_name': 'Student',
            'university_id': self.university.id
        }
        
        serializer = StudentSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('first_name', serializer.errors)


class PermissionTestCase(APITestCase):
    """Test cases for custom permissions"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            password='pass123'
        )
        self.user2 = User.objects.create_user(
            username='user2', 
            password='pass123'
        )
        
        self.university = University.objects.create(name='Permission University')
        
        self.student = Student.objects.create(
            first_name='Protected',
            last_name='Student',
            user=self.user1,
            university=self.university
        )
        
        # Authenticate as user2
        refresh = RefreshToken.for_user(self.user2)
        self.access_token = str(refresh.access_token)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
    
    def test_user_cannot_access_other_users_students(self):
        """Test that users cannot access students belonging to other users"""
        url = reverse('student-detail', kwargs={'pk': self.student.id})
        response = self.client.get(url)
        
        # Should return 404 because the student doesn't exist in user2's queryset
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
