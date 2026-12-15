
from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


MAX_PHOTO_SIZE = 2 * 1024 * 1024
MAX_RESUME_SIZE = 5 * 1024 * 1024

ALLOWED_IMAGE_FORMATS = {
    "JPEG": {".jpg", ".jpeg"},
    "PNG": {".png"},
    "WEBP": {".webp"},
}


def validate_profile_photo(file):
    extension = Path(file.name).suffix.lower()

    if file.size > MAX_PHOTO_SIZE:
        raise ValidationError("Profile photo must not exceed 2 MB.")

    try:
        file.seek(0)

        image = Image.open(file)
        image.verify()

        if image.format not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError(
                "Only JPG, PNG and WebP images are allowed."
            )

        if extension not in ALLOWED_IMAGE_FORMATS[image.format]:
            raise ValidationError(
                "The image extension does not match its actual format."
            )

    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError("Upload a valid image file.")

    finally:
        file.seek(0)


def validate_resume(file):
    extension = Path(file.name).suffix.lower()

    if file.size > MAX_RESUME_SIZE:
        raise ValidationError("Resume must not exceed 5 MB.")

    if extension != ".pdf":
        raise ValidationError("Only PDF resumes are allowed.")

    file.seek(0)
    signature = file.read(5)
    file.seek(0)

    if signature != b"%PDF-":
        raise ValidationError("Upload a valid PDF file.")
