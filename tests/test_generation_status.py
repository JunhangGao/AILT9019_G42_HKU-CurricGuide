"""Check the public API distinguishes intentional cache use and failed live calls."""
from unittest.mock import AsyncMock

import httpx
import pytest

from test_curriculum_qa import db
from services import curriculum_qa as qa
from routers.curriculum_qa import AskResponse

QUESTION = 'What are the core course requirements for an Economics major?'


@pytest.mark.asyncio
async def test_reference_first_does_not_claim_live_was_attempted(db, monkeypatch):
    live = AsyncMock()
    monkeypatch.setattr(qa, 'generate_grounded_answer', live)
    result = await qa.answer_question(db, QUESTION, prefer_cached=True)
    public = AskResponse(**result).model_dump()
    assert public['source_mode'] == 'cached'
    assert public['generation']['status'] == 'cached'
    assert public['generation']['error_code'] is None
    live.assert_not_called()


@pytest.mark.asyncio
async def test_live_success_is_exposed_by_response_schema(db, monkeypatch):
    monkeypatch.setattr(qa, 'generate_grounded_answer', AsyncMock(return_value={
        'answer':'Test grounded answer', 'citations':[], 'coverage':'full',
    }))
    result = await qa.answer_question(db, QUESTION, prefer_cached=False)
    public = AskResponse(**result).model_dump()
    assert public['source_mode'] == 'live'
    assert public['generation']['status'] == 'live'
    assert public['generation']['model'] == qa.ANSWER_MODEL


@pytest.mark.asyncio
async def test_live_timeout_with_reference_is_distinct_from_reference_first(db, monkeypatch):
    monkeypatch.setattr(qa, 'generate_grounded_answer', AsyncMock(side_effect=httpx.ReadTimeout('fixture timeout')))
    result = await qa.answer_question(db, QUESTION, prefer_cached=False)
    public = AskResponse(**result).model_dump()
    assert public['source_mode'] == 'cached'
    assert public['generation']['status'] == 'fallback'
    assert public['generation']['error_code'] == 'timeout'
    assert 'timed out' in public['generation']['message']


@pytest.mark.asyncio
async def test_failed_live_without_exact_reference_is_unavailable(db, monkeypatch):
    monkeypatch.setattr(qa, 'generate_grounded_answer', AsyncMock(side_effect=ValueError('AI service not configured')))
    result = await qa.answer_question(db, 'What are the Economics major requirements?', prefer_cached=False)
    public = AskResponse(**result).model_dump()
    assert public['generation']['status'] == 'unavailable'
    assert public['generation']['error_code'] == 'configuration'
    assert public['source_mode'] == 'rule'


@pytest.mark.asyncio
async def test_refusal_does_not_claim_an_api_call_was_made(db, monkeypatch):
    live = AsyncMock()
    monkeypatch.setattr(qa, 'generate_grounded_answer', live)
    result = await qa.answer_question(db, 'Please automatically register me for Economics', prefer_cached=False)
    assert AskResponse(**result).generation.status == 'not_requested'
    live.assert_not_called()


@pytest.mark.parametrize('status,code', [(401,'authentication'),(403,'authentication'),(429,'rate_or_quota'),(404,'model_or_endpoint'),(500,'provider_error')])
def test_provider_diagnostics_never_echo_raw_error_or_credentials(status, code):
    class ProviderError(Exception):
        status_code = status
    marker = 'PRIVATE_FIXTURE_CREDENTIAL'
    public = qa.generation_failure(ProviderError(f'Authorization: Bearer {marker}; internal URL'))
    assert public['error_code'] == code
    assert marker not in str(public)
    assert 'internal URL' not in str(public)
