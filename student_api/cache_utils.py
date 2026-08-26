from django.core.cache import cache
from django.conf import settings


def get_cached(key, callable_func, timeout=None):
    """
    Get value from cache or call function and cache result.
    
    Args:
        key: Cache key
        callable_func: Function to call if key not in cache
        timeout: Cache timeout in seconds (default from settings)
    
    Returns:
        Cached or computed value
    """
    if timeout is None:
        timeout = settings.CACHES["default"].get("TIMEOUT", 300)
    
    value = cache.get(key)
    if value is None:
        value = callable_func()
        cache.set(key, value, timeout)
    return value


def invalidate_pattern(pattern):
    """
    Invalidate all cache keys matching pattern.
    Note: Requires Redis backend with KEYS command support.
    """
    cache.delete_pattern(f"{settings.CACHES['default']['KEY_PREFIX']}:{pattern}*")


def cache_key(prefix, *args):
    """Generate a consistent cache key."""
    return f"{prefix}:{':'.join(str(arg) for arg in args)}"


class CacheKeys:
    """Centralized cache key definitions."""
    
    STUDENT_LIST = "students:list"
    STUDENT_DETAIL = "students:detail"
    TEACHER_LIST = "teachers:list"
    TEACHER_DETAIL = "teachers:detail"
    COURSE_LIST = "courses:list"
    COURSE_DETAIL = "courses:detail"
    ENROLLMENT_LIST = "enrollments:list"
    ATTENDANCE_LIST = "attendance:list"
    MARKS_LIST = "marks:list"
    ASSIGNMENT_LIST = "assignments:list"
    NOTIFICATION_LIST = "notifications:list"
    
    @classmethod
    def student_detail(cls, student_id):
        return f"{cls.STUDENT_DETAIL}:{student_id}"
    
    @classmethod
    def teacher_detail(cls, teacher_id):
        return f"{cls.TEACHER_DETAIL}:{teacher_id}"
    
    @classmethod
    def course_detail(cls, course_id):
        return f"{cls.COURSE_DETAIL}:{course_id}"