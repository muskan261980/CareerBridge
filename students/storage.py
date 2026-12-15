 
from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivateResumeStorage(FileSystemStorage):

    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            "location",
            settings.BASE_DIR / "private_media"
        )
        kwargs.setdefault(
            "base_url",
            "/private-resumes/"
        )

        super().__init__(*args, **kwargs)


private_resume_storage = PrivateResumeStorage()
