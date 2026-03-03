from enum import Enum


class ResourceAction(str, Enum):
    READ = "read"
    EDIT = "edit"
    DELETE = "delete"
    CREATE = "create"