import json, os, urllib.error, urllib.request
from dataclasses import dataclass, field
from typing import Dict, List, Optional, AsyncIterator

class ChatBackendError(Exception): pass
class ConfigurationError(ChatBackendError): pass
class UnknownProviderError(ChatBackendError): pass
class ProviderResponseError(ChatBackendError): pass

@dataclass
class NormalizedResult:
    provider: str
    text: str
    finish_reason: str = "stop"
    def to_dict(self):
        return {"provider": self.provider, "text": self.text, "finish_reason": self.finish_reason}

@dataclass
class Conversation:
    system_prompt: str = "You are a helpful assistant."
    messages: List[Dict[str, str]] = field(default_factory=list)
    def __post_init__(self):
        if not self.messages:
            self.messages.append({"role":"system","content":self.system_prompt})
    def add_user(self, text):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("User message cannot be empty.")
        self.messages.append({"role":"user","content":text.strip()})
    def add_assistant(self, text):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Assistant message cannot be empty.")
        self.messages.append({"role":"assistant","content":text.strip()})

class FixtureProvider:
    name = "mock"
    def __init__(self, fixture_mode="valid"): self.fixture_mode = fixture_mode
    def complete(self, messages):
        if self.fixture_mode == "exception":
            raise ChatBackendError("Fixture provider simulated an exception.")
        if self.fixture_mode == "empty":
            raise ProviderResponseError("Provider returned empty text.")
        latest = next((m["content"] for m in reversed(messages) if m["role"]=="user"), "")
        return NormalizedResult(self.name, f"Mock response: {latest}")

class OpenAIProvider:
    name = "openai"
    endpoint = "https://api.openai.com/v1/chat/completions"
    def __init__(self, api_key=None, model="gpt-4o-mini"):
        self.api_key = api_key if api_key is not None else os.getenv("OPENAI_API_KEY")
        self.model = model
    def complete(self, messages):
        if not self.api_key or not self.api_key.strip():
            raise ConfigurationError("OPENAI_API_KEY is missing. Set it in the backend environment before using live OpenAI mode.")
        body = json.dumps({"model":self.model,"messages":messages}).encode()
        req = urllib.request.Request(self.endpoint, data=body,
            headers={"Authorization":f"Bearer {self.api_key}","Content-Type":"application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp: data=json.loads(resp.read().decode())
        except urllib.error.URLError as exc:
            raise ChatBackendError(f"OpenAI network/API request failed: {exc}") from exc
        try:
            text=data["choices"][0]["message"]["content"]
            finish=data["choices"][0].get("finish_reason") or "stop"
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderResponseError("OpenAI returned an unexpected response structure.") from exc
        if not isinstance(text,str) or not text.strip(): raise ProviderResponseError("OpenAI returned empty text.")
        return NormalizedResult(self.name,text.strip(),str(finish))

class GeminiProvider:
    name = "gemini"
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    def __init__(self, api_key=None, model="gemini-2.0-flash"):
        self.api_key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY")
        self.model=model
    def complete(self, messages):
        if not self.api_key or not self.api_key.strip():
            raise ConfigurationError("GEMINI_API_KEY is missing. Set it in the backend environment before using live Gemini mode.")
        contents=[]
        for m in messages:
            if m["role"]=="system": continue
            contents.append({"role":"model" if m["role"]=="assistant" else "user","parts":[{"text":m["content"]}]})
        url=self.endpoint.format(model=self.model)
        req=urllib.request.Request(url,data=json.dumps({"contents":contents}).encode(),
            headers={"Content-Type":"application/json","x-goog-api-key":self.api_key},method="POST")
        try:
            with urllib.request.urlopen(req,timeout=30) as resp: data=json.loads(resp.read().decode())
        except urllib.error.URLError as exc:
            raise ChatBackendError(f"Gemini network/API request failed: {exc}") from exc
        try: text=data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError,IndexError,TypeError) as exc:
            raise ProviderResponseError("Gemini returned an unexpected response structure.") from exc
        if not isinstance(text,str) or not text.strip(): raise ProviderResponseError("Gemini returned empty text.")
        return NormalizedResult(self.name,text.strip())

def select_provider(provider_name, mode=None):
    name=provider_name.strip().lower() if isinstance(provider_name,str) else ""
    if name not in {"mock","openai","gemini"}:
        raise UnknownProviderError(f"Unknown provider '{provider_name}'. Choose one of: mock, openai, gemini.")
    execution=(mode or os.getenv("CHAT_MODE","fixture")).strip().lower()
    if execution not in {"fixture","live"}: raise ConfigurationError("CHAT_MODE must be either 'fixture' or 'live'.")
    if name=="mock" or execution=="fixture": return FixtureProvider()
    if name=="openai": return OpenAIProvider()
    return GeminiProvider()

def chat(provider, conversation, user_text):
    conversation.add_user(user_text)
    result=provider.complete(conversation.messages)
    if not isinstance(result.text,str) or not result.text.strip(): raise ProviderResponseError("Provider returned empty text.")
    conversation.add_assistant(result.text)
    return result

async def simulated_stream(chunks=None, interrupt_after=None) -> AsyncIterator[str]:
    for i, chunk in enumerate(list(chunks if chunks is not None else ["Hello"," from"," stream"])):
        if interrupt_after is not None and i >= interrupt_after:
            raise ChatBackendError("Streaming interrupted before completion.")
        yield chunk

async def collect_stream(chunks=None, interrupt_after=None):
    collected=[]
    try:
        async for chunk in simulated_stream(chunks,interrupt_after): collected.append(chunk)
    except ChatBackendError: raise
    return "".join(collected)
