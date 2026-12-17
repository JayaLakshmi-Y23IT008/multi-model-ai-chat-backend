from .chat_backend import ChatBackendError, Conversation, chat, select_provider

def main():
    print("MULTI-MODEL AI CHAT BACKEND")
    print("Providers: mock | openai | gemini")
    try:
        provider=select_provider(input("Select provider: ").strip())
    except ChatBackendError as exc:
        print(f"Configuration error: {exc}")
        return
    conversation=Conversation()
    print("Chat started. Type 'exit' to quit.")
    while True:
        try:
            message=input("\nYou: ")
            if message.strip().lower()=="exit":
                print("Goodbye!")
                break
            if not message.strip():
                print("Input error: message cannot be empty.")
                continue
            result=chat(provider,conversation,message)
            print(f"Assistant [{result.provider}]: {result.text}")
        except ChatBackendError as exc:
            print(f"Chat error: {exc}")
        except (EOFError,KeyboardInterrupt):
            print("\nGoodbye!")
            break

if __name__=="__main__": main()
