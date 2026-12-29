
from pydantic import BaseModel, HttpUrl


class VideoUrlRequest(BaseModel):
    url: HttpUrl
    title: str