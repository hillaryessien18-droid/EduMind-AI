"""Demo course catalog used by `manage.py seed_demo`.

Each course is a dict with its outline: modules -> lessons, where a lesson is
(title, estimated_minutes, markdown_content). `image` names a file in
courses/seed_images/ (photos from Unsplash, free to use under the Unsplash License).
"""
from .business import COURSES as BUSINESS
from .data_cloud import COURSES as DATA_CLOUD
from .design import COURSES as DESIGN
from .development import COURSES as DEVELOPMENT
from .security import COURSES as SECURITY

COURSES = DESIGN + DEVELOPMENT + DATA_CLOUD + BUSINESS + SECURITY
