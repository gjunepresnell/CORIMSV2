# your_app/utils.py

def get_changes(old_instance, new_instance, fields=None):
    """
    Compares old and new instance, returns dict of changed fields with [old, new] values.
    If fields is None, compares all fields.
    """
    changes = {}
    if not old_instance:
        return changes  # No old to compare

    for field in (fields or new_instance._meta.fields):
        field_name = field.name if hasattr(field, 'name') else field
        old_value = getattr(old_instance, field_name, None)
        new_value = getattr(new_instance, field_name, None)
        if old_value != new_value:
            changes[field_name] = [old_value, new_value]
    return changes
