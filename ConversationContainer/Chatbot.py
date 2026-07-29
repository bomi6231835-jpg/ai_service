from common import client, model
from retry import retry

class Chatbot:
    def __init__(
        self,
        instructions="You are a helpful assistant.",
        use_model=model.basic,
        conversation_id=None
    ):
        self.model = use_model
        self.instructions = instructions

        if conversation_id:  # 기존 Conversation 재사용
            self.conversation = client.conversations.retrieve(
                conversation_id=conversation_id
            )
        else:  # 새 Conversation 생성
            self.conversation = client.conversations.create()

    @retry(tries=3, delay=2)
    def send_message(self, user_message):
        response = client.responses.create(
            model=self.model,
            # Conversation 상태 유지
            conversation=self.conversation.id,
            # System Prompt 역할
            instructions=self.instructions,
            # 사용자 입력
            input=user_message
        )

        return response.output_text

    @property
    def conversation_id(self):
        return self.conversation.id

if __name__ == "__main__":
    chatbot = Chatbot(
        use_model=model.basic,
        instructions="너는 친절한 선생님이다."
    )

    try:
        response_message = chatbot.send_message("안녕 나는 조예연이야")
        print(response_message)

        response_message = chatbot.send_message("나는 수원에 살고 있어")
        print(response_message)

        response_message = chatbot.send_message("내가 사는 곳의 날씨는 어떠지?")
        print(response_message)

        response_message = chatbot.send_message("내 이름이 뭐라고?")
        print(response_message)

    except Exception as e:
        print(f"conversation api error : {e}")
