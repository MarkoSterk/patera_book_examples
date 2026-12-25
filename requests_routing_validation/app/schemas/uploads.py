from pydantic import BaseModel, Field
from patera import UploadedFile


class UploadInput(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    attachment: UploadedFile
