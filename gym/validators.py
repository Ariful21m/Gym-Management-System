from django.core.exceptions import ValidationError

def simple_password_validator(password, user=None):
    if len(password) < 8:
        raise ValidationError("Your password must be at least 8 characters long.")
    if password.isdigit():
        raise ValidationError("Your password cannot be entirely numeric.")