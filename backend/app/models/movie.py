from pydantic import BaseModel
from typing import List

class MovieResponse(BaseModel):
    id: str 
    title: str
    language: str
    genres: List[str]
    duration_min: int
    certification: str
    release_date: str
    cities: List[str]