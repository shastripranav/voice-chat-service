async def test_mock_reply_service_returns_response(mock_replies, canned_replies):
    service = mock_replies
    result = await service.generate([{"role": "user", "content": "Hello"}])
    assert isinstance(result, str)
    assert result in canned_replies


async def test_mock_reply_service_cycles_responses(mock_replies, canned_replies):
    service = mock_replies
    results = []
    for _ in range(len(canned_replies) + 1):
        resp = await service.generate([{"role": "user", "content": "test"}])
        results.append(resp)

    # should cycle back to first response
    assert results[0] == results[len(canned_replies)]


async def test_mock_reply_service_custom_responses(reply_factory):
    custom = ["Response A", "Response B"]
    service = reply_factory(responses=custom)

    r1 = await service.generate([{"role": "user", "content": "x"}])
    r2 = await service.generate([{"role": "user", "content": "y"}])

    assert r1 == "Response A"
    assert r2 == "Response B"


async def test_mock_reply_service_stream(mock_replies, canned_replies):
    service = mock_replies
    tokens = []
    async for token in service.generate_stream([{"role": "user", "content": "Hi"}]):
        tokens.append(token)

    assert len(tokens) > 0
    full = "".join(tokens).strip()
    assert full in canned_replies
