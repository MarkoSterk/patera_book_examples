from pydantic import BaseModel, Field, field_validator
from patera import UploadedFile


class DocumentForm(BaseModel):
    title: str = Field(min_length=1, max_length=80)


class DocumentFiles(BaseModel):
    document: UploadedFile
    images: list[UploadedFile] = []

    @field_validator("document")
    @classmethod
    def must_be_pdf(cls, value: UploadedFile) -> UploadedFile:
        if not value.filename.lower().endswith(".pdf"):
            raise ValueError("The document must be a PDF file")
        return value
