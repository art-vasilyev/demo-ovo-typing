from oslo_versionedobjects import base as ovo_base


class DemoObjectRegistry(ovo_base.VersionedObjectRegistry):
    pass


class BaseVersionedObject(ovo_base.VersionedObject):
    OBJ_PROJECT_NAMESPACE = "demo_ovo_typing"
