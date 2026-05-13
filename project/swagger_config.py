from drf_spectacular.openapi import AutoSchema


class SwaggerAutoSchema(AutoSchema):
    """
    Custom AutoSchema that replicates the tag logic from drf-yasg.
    
    Tag priority:
    1. Tags from overrides (set via @extend_schema decorator)
    2. Tags from view.tags attribute
    3. First segment of the operation path (e.g., 'api' from '/api/users/')
    """
    
    def get_tags(self, *args, **kwargs):
        """
        Get tags for the operation.
        Replicates the tag logic from drf-yasg.
        
        Tag priority:
        1. Tags from @extend_schema decorator (handled by parent)
        2. Tags from view.tags attribute
        3. First segment of the operation path
        4. Default behavior from parent class
        """
        # Extract path and method from args/kwargs
        path = args[0] if len(args) > 0 else kwargs.get('path', None)
        method = args[1] if len(args) > 1 else kwargs.get('method', None)
        
        # 1. Check view.tags attribute first (highest priority for our custom logic)
        view_tags = getattr(self.view, 'tags', None)
        if view_tags:
            return view_tags if isinstance(view_tags, list) else [view_tags]
        
        # 2. Get tags from parent (this includes @extend_schema decorator tags)
        # Only call parent if we have the required arguments
        parent_tags = []
        if path is not None and method is not None:
            try:
                parent_tags = super().get_tags(path, method)
            except (TypeError, AttributeError):
                parent_tags = []
        elif args:
            # Try with whatever args we got
            try:
                parent_tags = super().get_tags(*args, **kwargs)
            except (TypeError, AttributeError):
                parent_tags = []
        
        # 3. If parent returned tags (from @extend_schema), use those
        if parent_tags:
            return parent_tags
        
        # 4. Fallback to first path segment if no tags found
        if path:
            # Extract first non-empty segment from path
            # e.g., '/api/users/' -> 'api', '/users/' -> 'users'
            path_segments = [seg for seg in path.strip('/').split('/') if seg]
            if path_segments:
                return [path_segments[0]]
        
        # 5. Final fallback - return empty list or parent tags
        return parent_tags if parent_tags else []
    
    # def get_tags(self, operation_keys=None):
    #    tags = self.overrides.get('tags',None) or getattr(self.view, 'tags', [])
    #    if not tags:
    #        tags = [operation_keys[0]]
    #    return tags