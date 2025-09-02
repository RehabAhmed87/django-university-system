from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.urls import reverse

# Create your models here.


class TimeStampedModel(models.Model):
    """Abstract base class with self-updating created and modified fields"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True


class University(TimeStampedModel):
    name = models.CharField(
        max_length=200,
        unique=True,
        validators=[MinLengthValidator(2)],
        help_text="University name (2-200 characters)"
    )
    established_year = models.PositiveIntegerField(
        null=True, 
        blank=True,
        help_text="Year the university was established"
    )
    website = models.URLField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Universities"
        ordering = ['name']

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('university-detail', kwargs={'pk': self.pk})


class Course(TimeStampedModel):
    title = models.CharField(
        max_length=150,
        validators=[MinLengthValidator(3)],
        help_text="Course title (3-150 characters)"
    )
    code = models.CharField(
        max_length=10,
        unique=True,
        help_text="Unique course code (e.g., CS101)"
    )
    description = models.TextField(blank=True, null=True)
    credits = models.PositiveSmallIntegerField(
        default=3,
        help_text="Number of credit hours"
    )
    
    class Meta:
        ordering = ['code', 'title']

    def __str__(self):
        return f"{self.code} - {self.title}"
    
    def get_absolute_url(self):
        return reverse('course-detail', kwargs={'pk': self.pk})


class Student(TimeStampedModel):
    first_name = models.CharField(
        max_length=50,
        validators=[MinLengthValidator(2)],
        help_text="Student's first name"
    )
    last_name = models.CharField(
        max_length=50, 
        default='Unknown',
        validators=[MinLengthValidator(2)],
        help_text="Student's last name"
    )
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='student_profile'
    )
    university = models.ForeignKey(
        University, 
        on_delete=models.CASCADE,
        related_name='students'
    )
    courses = models.ManyToManyField(
        Course,
        blank=True,
        related_name='enrolled_students'
    )
    student_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        null=True,
        help_text="University student ID number"
    )
    enrollment_date = models.DateField(
        auto_now_add=True,
        help_text="Date of enrollment"
    )
    
    class Meta:
        ordering = ['last_name', 'first_name']
        unique_together = ['first_name', 'last_name', 'university']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_absolute_url(self):
        return reverse('student-detail', kwargs={'pk': self.pk})
    
    def save(self, *args, **kwargs):
        # Auto-generate student_id if not provided
        if not self.student_id:
            # Simple auto-generation - you might want more sophisticated logic
            last_student = Student.objects.filter(
                university=self.university
            ).order_by('id').last()
            
            if last_student and last_student.student_id:
                try:
                    last_num = int(last_student.student_id.split('-')[-1])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1
                
            self.student_id = f"{self.university.name[:3].upper()}-{new_num:04d}"
        
        super().save(*args, **kwargs)
