import asyncio, pytest
from src.chat_backend import *

@pytest.mark.parametrize("name", ["", "claude", "OPEN-AI", "unknown", "gemini-pro"])
def test_unknown_provider_rejected(name):
    with pytest.raises(UnknownProviderError): select_provider(name)

def test_known_provider_selection():
    assert select_provider("mock").name=="mock"
    assert select_provider("openai",mode="fixture").name=="mock"
    assert select_provider("gemini",mode="fixture").name=="mock"

def test_invalid_mode_rejected():
    with pytest.raises(ConfigurationError): select_provider("openai",mode="production")

def test_valid_fixture_normalized():
    r=chat(FixtureProvider(),Conversation(),"Hi")
    assert r.to_dict()=={"provider":"mock","text":"Mock response: Hi","finish_reason":"stop"}

def test_empty_fixture_response():
    with pytest.raises(ProviderResponseError): chat(FixtureProvider("empty"),Conversation(),"Hi")

def test_fixture_exception():
    with pytest.raises(ChatBackendError): chat(FixtureProvider("exception"),Conversation(),"Hi")

def test_empty_input():
    with pytest.raises(ValueError): Conversation().add_user(" ")

def test_two_conversations_are_isolated():
    a,b=Conversation(),Conversation()
    chat(FixtureProvider(),a,"first only")
    chat(FixtureProvider(),b,"second only")
    assert "second only" not in str(a.messages)
    assert "first only" not in str(b.messages)

def test_openai_missing_key_before_network(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    monkeypatch.setattr("urllib.request.urlopen",lambda *a,**k: (_ for _ in ()).throw(AssertionError("network called")))
    with pytest.raises(ConfigurationError,match="OPENAI_API_KEY is missing"):
        OpenAIProvider().complete([{"role":"user","content":"hi"}])

def test_gemini_missing_key_before_network(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    monkeypatch.setattr("urllib.request.urlopen",lambda *a,**k: (_ for _ in ()).throw(AssertionError("network called")))
    with pytest.raises(ConfigurationError,match="GEMINI_API_KEY is missing"):
        GeminiProvider().complete([{"role":"user","content":"hi"}])

def test_three_async_chunks():
    assert asyncio.run(collect_stream(["one","two","three"]))=="onetwothree"

def test_interrupted_stream():
    with pytest.raises(ChatBackendError,match="interrupted"):
        asyncio.run(collect_stream(["one","two","three"],interrupt_after=2))

def test_single_chunk():
    assert asyncio.run(collect_stream(["one"]))=="one"

def test_empty_stream():
    assert asyncio.run(collect_stream([]))==""

def test_empty_assistant_message():
    with pytest.raises(ValueError): Conversation().add_assistant(" ")
