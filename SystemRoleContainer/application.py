from flask import Flask, render_template, request

from Chatbot import Chatbot
from common import model
from characters import system_role, instruction

# Chatbot 객체 생성
chatbot=Chatbot(
    system_role=system_role,
    instruction=instruction,
    use_model=model.basic
)

application = Flask( __name__ )

@application.route( "/" )
def index():
    return "Hello, ChatGPT"

#chat-app 함수
@application.route( "/chat-app" )
def chat_app():
    return render_template( "chat.html" )  

# chat - api 함수
@application.route( "/chat-api", methods=['POST'] )
def chat_api():
    # 사용자 입력 내용
    print(f'request_message.json : {request.json}')
    user_input = request.json['request_message']

    chatbot.add_user_message(user_input)
    response = chatbot.send_request()
    chatbot.add_response_message(response)

    # 응답 결과 출력
    response_message = chatbot.get_last_response()  # 응답 출력
    chatbot.handle_token_limit(response)  # 토큰수 제어 메서드 실행
    chatbot.clear_context()  # instruction 삭제
    print(f'response_message : {response_message}')

    return {"response_message": response_message}

    #에코 동작 추가
    # print(f'request json: {request.json}')
    # return{"response_message": "나도" +  request.json["request_message"]}


if __name__ == "__main__":
    application.run( host = '0.0.0.0', port = 8080, debug = True )
