from datetime import datetime
from typing import Annotated
from pydantic import AfterValidator
from app.utils import BlogTime

# Stored timestamps are naive UTC; responses state the timezone.
UtcDatetime = Annotated[datetime, AfterValidator(BlogTime.as_utc)]
