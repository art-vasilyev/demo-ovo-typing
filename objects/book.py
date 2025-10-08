from oslo_versionedobjects import fields
from .base import DemoObjectRegistry, BaseVersionedObject


@DemoObjectRegistry.register
class Book(BaseVersionedObject):
    VERSION = "1.0"

    fields = {
        "id": fields.IntegerField(),
        "title": fields.StringField(),
        "author": fields.StringField(),
        "rating": fields.IntegerField(),
    }
