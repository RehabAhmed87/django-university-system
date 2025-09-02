import pandas as pd
from django.http import HttpResponse
from django.contrib import admin
from .models import Student, University, Course
from .tasks import export_students_to_excel

# Register your models here.

admin.site.register(Course)
admin.site.register(University)

# columns and custom fields (no django forms)

# decorator registers Student model with the Django admin site using StudentAdmin class as its configuration.


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "university")
    actions = ["export_selected_students"]  

    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    full_name.short_description = "Full Name"

    def export_selected_students(self, request, queryset):
        # This must be a list of all selected student IDs
        ids = list(queryset.values_list("id", flat=True))
        print("Exporting IDs:", ids)  # for debugging

        
        export_students_to_excel.delay(ids)

        self.message_user(request, f"Export started for {len(ids)} student(s).")

    export_selected_students.short_description = "Export selected students to Excel"
