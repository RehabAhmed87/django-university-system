from celery import shared_task
import pandas as pd
from university.models import Student
from django.core.files.storage import default_storage
from openpyxl.utils import get_column_letter
from datetime import datetime
@shared_task
def export_students_to_excel(student_ids):
    students = (
        Student.objects.filter(id__in=student_ids)
        .select_related("university")
        .prefetch_related("courses")
    )

    data = []
    for student in students:
        data.append({
            "ID": student.id,
            "Full Name": f"{student.first_name} {student.last_name}",
            "University": student.university.name,
            "Courses": ", ".join(c.title for c in student.courses.all()),
        })

    # Now write after loop is complete
    df = pd.DataFrame(data)
    #Sort by ID
    df = df.sort_values(by="ID")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"exports/student_export_{timestamp}.xlsx"

    with pd.ExcelWriter(default_storage.path(path), engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Students")

        worksheet = writer.sheets["Students"]

        for i, column in enumerate(df.columns, start=1):
            max_length = max(
                df[column].astype(str).map(len).max(),
                len(column),
            )
            col_letter = get_column_letter(i)
            worksheet.column_dimensions[col_letter].width = max_length + 2

    return f"Exported {len(data)} students to {path}"
