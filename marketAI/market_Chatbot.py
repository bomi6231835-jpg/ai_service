from os import remove

import math

from common import model, client, gpt_num_tokens, makeup_response

class Chatbot:
    def __init__(self, system_role, instruction, use_model=model.basic):
        """context 초기화 및 시스템 역할 설정"""
        self.model = use_model
        self.context = [
            {"role": "system", "content": system_role}
        ]
        self.instruction = instruction # 지시사항 추가
        self.max_token_size = 16*1024

    # 누적 token 수가 임계점을 넘지 않도록 제어
    def handle_token_limit(self, response):
        try:
            if response["usage"]["total_tokens"] > self.max_token_size:
                remove_size = math.ceil(len(self.context) / 10)
                self.context = self.context[0] + self.context[remove_size +1:]
        except Exception as e:
            print(f'handle_tocken_limit exception:{e}')

    def add_user_message(self, message: str):
        """사용자 메시지를 context에 추가"""
        self.context.append({"role": "user", "content": message})

    def _send_request(self):  # _ : 내장 메서드(외부에서 접근불가)
        """현재 context를 API에 전송하고 응답 받기"""
        try:
            # 현재 context의 max_token 크기를 벗어날 떄 처리
            if gpt_num_tokens(self.context)>self.max_token_size:
                self.context.pop()
                return makeup_response('메세지를 조금 짧게 보내줄래?')

            response = client.chat.completions.create(
                model=self.model,
                messages=self.context,
                temperature=0.5,
                top_p=1,
                max_tokens=256,
                frequency_penalty=0,
                presence_penalty=0
            ).model_dump()
        except Exception as e:
            print(f'Exception 오류({type(e)}) 발생:{e}')
        return response

    #api 요청전에 context 마지막에 instruction 추가
    def send_request(self):
        self.context[-1]["content"] += self.instruction
        return self._send_request()

    # 답변 받은 후 context에서 instruction 삭제
    def clear_context(self):
        for idx in reversed(range(len(self.context))):
            if self.context[idx]["role"] == "user":
                self.context[idx]["content"] = self.context[idx]["content"].split('instruction:\n')[0].strip()
                break

    def add_response_message(self, response: dict):
        """응답 메시지를 context에 추가"""
        assistant_msg = response["choices"][0]["message"]
        self.context.append({
            "role": assistant_msg["role"],
            "content": assistant_msg["content"]
        })

    def get_last_response(self) -> str:
        """마지막 응답 내용을 콘솔에 출력 후 반환"""
        last_msg = self.context[-1]["content"]
        print(last_msg)
        return last_msg
