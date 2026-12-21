from voice_chatbot.llm.mock import MOCK_RESPONSES, MockLLM


async def test_mock_reply_service_returns_response():
    service = MockLLM()
    result = await service.generate([{"role": "user", "content": "Hello"}])
    assert isinstance(result, str)
    assert result in MOCK_RESPONSES


async def test_mock_reply_service_cycles_responses():
    service = MockLLM()
    results = []
    for _ in range(len(MOCK_RESPONSES) + 1):
        resp = await service.generate([{"role": "user", "content": "test"}])
        results.append(resp)

    # should cycle back to first response
    assert results[0] == results[len(MOCK_RESPONSES)]


async def test_mock_reply_service_custom_responses():
    custom = ["Response A", "Response B"]
    service = MockLLM(responses=custom)

    r1 = await service.generate([{"role": "user", "content": "x"}])
    r2 = await service.generate([{"role": "user", "content": "y"}])

    assert r1 == "Response A"
    assert r2 == "Response B"


async def test_mock_reply_service_stream():
    service = MockLLM()
    tokens = []
    async for token in service.generate_stream([{"role": "user", "content": "Hi"}]):
        tokens.append(token)

    assert len(tokens) > 0
    full = "".join(tokens).strip()
    assert full in MOCK_RESPONSES
