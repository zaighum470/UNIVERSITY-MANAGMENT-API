from django.core.cache import cache
from django.conf import settings


class CacheMixin:
    """
    Mixin to add caching to list and retrieve actions in ViewSets.
    """
    cache_prefix = None
    cache_timeout = None
    
    def get_cache_prefix(self):
        if self.cache_prefix is None:
            return self.basename if hasattr(self, 'basename') else self.__class__.__name__.lower().replace('viewset', '')
        return self.cache_prefix
    
    def get_cache_timeout(self):
        if self.cache_timeout is None:
            return settings.CACHES["default"].get("TIMEOUT", 300)
        return self.cache_timeout
    
    def get_list_cache_key(self, request):
        prefix = self.get_cache_prefix()
        params = str(request.query_params) if request.query_params else ""
        return f"{prefix}:list:{hash(params)}"
    
    def get_detail_cache_key(self, pk):
        prefix = self.get_cache_prefix()
        return f"{prefix}:detail:{pk}"
    
    def invalidate_cache(self):
        prefix = self.get_cache_prefix()
        cache.delete_pattern(f"{settings.CACHES['default']['KEY_PREFIX']}:{prefix}:*")
    
    def list(self, request, *args, **kwargs):
        cache_key = self.get_list_cache_key(request)
        timeout = self.get_cache_timeout()
        response_data = cache.get(cache_key)
        if response_data is None:
            response = super().list(request, *args, **kwargs)
            cache.set(cache_key, response.data, timeout)
            return response
        from rest_framework.response import Response
        return Response(response_data)
    
    def retrieve(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        cache_key = self.get_detail_cache_key(pk)
        timeout = self.get_cache_timeout()
        response_data = cache.get(cache_key)
        if response_data is None:
            response = super().retrieve(request, *args, **kwargs)
            cache.set(cache_key, response.data, timeout)
            return response
        from rest_framework.response import Response
        return Response(response_data)
    
    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        self.invalidate_cache()
        return response
    
    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        self.invalidate_cache()
        return response
    
    def partial_update(self, request, *args, **kwargs):
        response = super().partial_update(request, *args, **kwargs)
        self.invalidate_cache()
        return response
    
    def destroy(self, request, *args, **kwargs):
        response = super().destroy(request, *args, **kwargs)
        self.invalidate_cache()
        return response