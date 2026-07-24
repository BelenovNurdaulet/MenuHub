from .restaurant import restaurant_schema
from .settings import get_schema, patch_schema
from .working_hours import working_hours_get_schema, working_hours_patch_schema
from .social_link import social_links_get_schema, social_links_patch_schema
from .contact import contact_schema

__all__ = [
    'restaurant_schema',
    'get_schema',
    'patch_schema',
    'working_hours_get_schema',
    'working_hours_patch_schema',
    'social_links_get_schema',
    'social_links_patch_schema',
    'contact_schema',
]
