"""Provider configuration checks without contacting the paid API."""
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from schemas.aihub import GenTxtRequest, ChatMessage
from services.aihub import AIHubService
from core.config import Settings


def test_settings_repr_omits_api_key():
    configuration = Settings(app_ai_key='fixture-not-a-real-secret')
    assert 'fixture-not-a-real-secret' not in repr(configuration)


@pytest.mark.asyncio
async def test_optional_thinking_flag_is_forwarded(monkeypatch):
    service = AIHubService.__new__(AIHubService)
    create = AsyncMock(return_value=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='OK'))], usage=None))
    service.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    result = await service.gentxt(GenTxtRequest(messages=[ChatMessage(role='user',content='Test')], model='qwen3.8-flash', enable_thinking=False))
    assert result.content == 'OK'
    assert create.call_args.kwargs['extra_body'] == {'enable_thinking':False}


@pytest.mark.asyncio
async def test_standard_openai_request_has_no_provider_extension():
    service = AIHubService.__new__(AIHubService)
    create = AsyncMock(return_value=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='OK'))], usage=None))
    service.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    await service.gentxt(GenTxtRequest(messages=[ChatMessage(role='user',content='Test')], model='fixture'))
    assert 'extra_body' not in create.call_args.kwargs


@pytest.mark.asyncio
async def test_inline_citation_numbers_match_displayed_citations(monkeypatch):
    import json
    from services import curriculum_qa as qa
    client = SimpleNamespace(gentxt=AsyncMock(return_value=SimpleNamespace(content=json.dumps({
        'answer':'Supported by [2].', 'coverage':'full', 'used_citations':[2],
    }),usage=None)))
    monkeypatch.setattr(qa,'AIHubService',lambda:client)
    passages=[dict(source_id=i,section='Facts',source_title=f'Source {i}',source_url=f'https://example.hku.hk/{i}',curriculum_year='2025-26',content='Source fact') for i in [1,2]]
    result=await qa.generate_grounded_answer('Test',passages,'2025-26',{})
    assert 'Supported by [1].' in result['answer']
    assert result['citations'][0]['source_title']=='Source 2'
    assert qa.DISCLAIMER in result['answer']
