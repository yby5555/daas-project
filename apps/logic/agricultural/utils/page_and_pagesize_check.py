from apps.utils.common import validate_pagination_params

def new_validate_pagination_params(max_page=10, max_page_size=10):
    def decorator(f):
        return validate_pagination_params(f, max_page=max_page, max_page_size=max_page_size)
    return decorator
