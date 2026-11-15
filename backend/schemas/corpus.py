"""Contracts for local curator preview/import; no schema migration required."""
from typing import Literal
from urllib.parse import urlsplit
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CorpusPassage(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    section: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=10, max_length=6000)
    keywords: str = Field(default='', max_length=500)


class CorpusPreviewRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    input_type: Literal['text', 'pdf']
    text: str = Field(default='', max_length=80000)
    file_base64: str = Field(default='', max_length=7_000_000)
    first_page: int = Field(default=1, ge=1, le=60)
    last_page: int | None = Field(default=None, ge=1, le=60)

    @model_validator(mode='after')
    def matching_content(self):
        if self.input_type == 'text' and (not self.text.strip() or self.file_base64):
            raise ValueError('Paste text for text mode; PDF data must be empty.')
        if self.input_type == 'pdf' and (not self.file_base64 or self.text.strip()):
            raise ValueError('Choose a PDF for PDF mode; pasted text must be empty.')
        if self.last_page is not None and self.last_page < self.first_page:
            raise ValueError('Last page must not precede first page.')
        return self


class CorpusMetadata(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=250)
    faculty: str = Field(min_length=1, max_length=200)
    programme: str = Field(min_length=1, max_length=150)
    programme_type: Literal['major', 'minor', 'course', 'policy']
    curriculum_year: str
    source_url: str = Field(max_length=2000)
    source_type: Literal['handbook page', 'pdf', 'syllabus']
    notes: str = Field(default='', max_length=3000)
    content_kind: Literal['verbatim', 'curated'] = 'curated'

    @field_validator('source_url')
    @classmethod
    def official_link(cls, value):
        parsed = urlsplit(value)
        host = parsed.hostname or ''
        if parsed.scheme != 'https' or not (host == 'hku.hk' or host.endswith('.hku.hk')) or parsed.username:
            raise ValueError('Use an HTTPS link on hku.hk or an HKU subdomain.')
        return value

    @field_validator('curriculum_year')
    @classmethod
    def academic_year(cls, value):
        if not re.fullmatch(r'20\d{2}-\d{2}', value) or int(value[-2:]) != (int(value[:4])+1) % 100:
            raise ValueError('Use a consecutive academic year, for example 2025-26.')
        return value


class CorpusSaveRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    metadata: CorpusMetadata
    passages: list[CorpusPassage] = Field(min_length=1, max_length=100)
    confirmed: bool = False
    source_id: int | None = Field(default=None, ge=1)
    expected_revision: str | None = None
    file_sha256: str | None = Field(default=None, pattern=r'^[a-f0-9]{64}$')

    @model_validator(mode='after')
    def confirmed_content(self):
        if not self.confirmed:
            raise ValueError('Review the passages and confirm their source, programme and year before importing.')
        if sum(len(p.content) for p in self.passages) > 80000:
            raise ValueError('Import at most 80,000 text characters at a time.')
        if self.source_id is not None and not self.expected_revision:
            raise ValueError('Reload the source before editing it.')
        if len({p.section for p in self.passages}) != len(self.passages):
            raise ValueError('Passage section labels must be unique.')
        return self
