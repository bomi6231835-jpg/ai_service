from flask import Flask, render_template, request

from Chatbot import Chatbot
from parallel_function_calling import FunctionCalling, tools
from common import model
from characters import system_role, instruction

# Chatbot 객체 생성
chatbot=Chatbot(
    system_role=system_role,
    instruction=instruction,
    use_model=model.basic
)

# Function Calling 객체생성
func_calling = FunctionCalling(model=model.basic)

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

    # Chatbot 객체를 이용하여 ChatGPT에 요청 및 응답 수신
    chatbot.add_user_message(user_input)

    # ChatGPT 에게 함수 사양을 토대로 사용자 메시지에 호응하는 함수 정보 분석 요청
    analyzed, analyzed_dict = func_calling.analyze(user_input, tools)

    # ChatGPT 가 함수 호출이 필요하다고 분석했는지 여부 체크
    if analyzed_dict.get("tool_calls"):
        # ChatGPT 가 분석해 준 함수 호출
        response = func_calling.run(analyzed, analyzed_dict, chatbot.context[:])
        chatbot.add_response_message(response)  # 응답 메시지 context에 추가
    else:
        response = chatbot.send_request()  # API 요청
        chatbot.add_response_message(response)  # 응답 메시지 context에 추가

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
