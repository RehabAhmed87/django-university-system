from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class University(models.Model):
    name=models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Course(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title
    
class Student(models.Model):
    name = models.CharField(max_length=100)

    user=models.ForeignKey(User,on_delete=models.CASCADE)
    
    university = models.ForeignKey(University, on_delete= models.CASCADE)

    courses = models.ManyToManyField(Course)

    def __str__(self):
        return self.name

    