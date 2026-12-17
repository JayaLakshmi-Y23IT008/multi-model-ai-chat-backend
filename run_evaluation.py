import asyncio, csv, sys
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT))
from src.chat_backend import (
    ChatBackendError, ConfigurationError, Conversation, FixtureProvider,
    GeminiProvider, OpenAIProvider, ProviderResponseError,
    UnknownProviderError, chat, collect_stream, select_provider
)
def expect(exc_type, fn):
    try: fn()
    except exc_type: return
    raise AssertionError(f"Expected {exc_type.__name__}")
def same(a,b):
    if a!=b: raise AssertionError(f"Expected {b!r}, got {a!r}")
def conversation_check():
    a,b=Conversation(),Conversation()
    chat(FixtureProvider(),a,"first only")
    chat(FixtureProvider(),b,"second only")
    if "second only" in str(a.messages) or "first only" in str(b.messages):
        raise AssertionError("Conversation histories leaked")
def main():
    checks=[
      ("Provider selector accepts mock",lambda: same(select_provider("mock").name,"mock")),
      ("Unknown provider rejected",lambda: expect(UnknownProviderError,lambda:select_provider("not-a-provider"))),
      ("OpenAI missing key rejected locally",lambda: expect(ConfigurationError,lambda:OpenAIProvider(api_key="").complete([{"role":"user","content":"x"}]))),
      ("Gemini missing key rejected locally",lambda: expect(ConfigurationError,lambda:GeminiProvider(api_key="").complete([{"role":"user","content":"x"}]))),
      ("Valid fixture response normalized",lambda:same(chat(FixtureProvider(),Conversation(),"hello").text,"Mock response: hello")),
      ("Empty fixture response handled",lambda:expect(ProviderResponseError,lambda:chat(FixtureProvider("empty"),Conversation(),"hello"))),
      ("Provider exception handled",lambda:expect(ChatBackendError,lambda:chat(FixtureProvider("exception"),Conversation(),"hello"))),
      ("Two conversation objects isolated",conversation_check),
      ("Three async chunks combined",lambda:same(asyncio.run(collect_stream(["A","B","C"])),"ABC")),
      ("Interrupted stream raises error",lambda:expect(ChatBackendError,lambda:asyncio.run(collect_stream(["A","B","C"],2)))),
      ("Empty stream boundary",lambda:same(asyncio.run(collect_stream([])),"")),
      ("Single chunk boundary",lambda:same(asyncio.run(collect_stream(["x"])),"x"))
    ]
    rows=[]
    for name,fn in checks:
        try: fn(); rows.append([name,"PASS","Executed successfully"])
        except Exception as e: rows.append([name,"FAIL",f"{type(e).__name__}: {e}"])
    with (ROOT/"evaluation.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["test_case","actual_result","execution_observation"]); w.writerows(rows)
    print(f"Evaluation: {sum(r[1]=='PASS' for r in rows)}/{len(rows)} passed")
    print(f"Actual results written to {ROOT/'evaluation.csv'}")
if __name__=="__main__": main()
