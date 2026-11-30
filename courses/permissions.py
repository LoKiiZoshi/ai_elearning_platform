from rest_framework import permissions

class IsInstructorOrReadOnly(permissions.BasePermission):
    """Anyone can read published courses; only instructors can create."""
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and (user.is_instructor or user.is_staff))

class IsCourseOwnerReadOnly(permissions.BasePermission):
    """Only the courses own instructor(or an admin) may modify it."""
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        User = request.user
        course = obj if hasattr(obj,"instructor") else obj.course
        return bool(
            User and user.is_authenticated and (course.instructor_id or user.is_staff)
         )
        

class IsEnrolledOwnerReadOnly(permissions.BasePermission):
    """
    Allow read access to a course's private details if the user is:
    - Staff
    - The course instructor
    - An enrolled student

    Only read-only requests are allowed.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user

        # Allow only read-only methods (GET, HEAD, OPTIONS)
        if not permissions.SAFE_METHODS.__contains__(request.method):
            return False

        # Deny unauthenticated users
        if not user.is_authenticated:
            return False

        # Allow staff members
        if user.is_staff:
            return True

        # Allow the course instructor
        if obj.instructor_id == user.id:
            return True

        # Allow enrolled students
        return obj.enrollments.filter(student_id=user.id).exists()
    