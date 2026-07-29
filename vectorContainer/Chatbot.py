# market_Chatbot.py
from common import model, client, gpt_num_tokens, makeup_response
import math
import threading
import time

from warning_agent import WarningAgent
from memory_manager import MemoryManager

class Chatbot:
    def __init__(self, system_role, instruction, use_model=model.basic, **kwargs):
        """context 초기화 및 시스템 역할 설정"""
        self.model = use_model
        self.context = [
            {"role": "system", "content": system_role}
        ]
        self.instruction = instruction  # 지시 추가
        self.max_token_size = 16 * 1024  # 최대 token 수
        # 파라미터 추가
        self.kwargs = kwargs
        self.user = kwargs["user"]
        self.assistant = kwargs["assistant"]
        self.warningAgent = self._create_warning_agent()
        # 메모리 추가 및 DB저장
        self.memoryManager = MemoryManager(**kwargs)  # MemoryManager에 role 전달
        self.context.extend(self.memoryManager.restore_chat())

        # 데몬 백그라운드 스레드 실행
        bg_thread = threading.Thread(target=self.background_task)
        bg_thread.daemon = True
        bg_thread.start()

    def _create_warning_agent( self ):
        return WarningAgent(
            model = self.model,
            user = self.user,
            assistant = self.assistant
        )

    def handle_token_limit(self, response):
        # 누적 token 수가 임계점을 넘지 않도록 제어
        try:
            if response['usage']['total_tokens'] > self.max_token_size:
                remove_size = math.ceil(len(self.context) / 10)
                self.context = [self.context[0]] + self.context[remove_size + 1:]
        except Exception as e:
            print(f'handle_token_limit exception : {e}')

    # openai로 전달할 context
    def to_openai_context( self ):
        return [{"role": v["role"], "content": v["content"]} for v in self.context ]

    # 대화 내용 저장
    def save_chat(self):
        self.memoryManager.save_chat(self.context)

    def add_user_message(self, message: str):
        """사용자 메시지를 context에 추가"""
        self.context.append({"role": "user", "content": message, "saved": False})

    def _send_request(self):  # _ : 내장 메서드(외부에서 접근 불가)
        """현재 context를 API에 전송하고 응답 받기"""
        try:
            context = self.to_openai_context()
            # 현재 context의 token 크기가 정해진 최대 크기를 벗어날 때 처리
            if gpt_num_tokens(self.context) > self.max_token_size:
                self.context.pop()
                return makeup_response('메시지를 조금 짧게 보내 줄래?')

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
            print(f'Exception 오류({type(e)} 발생 : {e})')
            return makeup_response('[Chatbot에 문제가 발생했습니다. 잠시 뒤 이용해 주세요.]')

        return response

    def send_request(self):
        # 사용자의 질문에 대해 유사 기억을 DB에서 검색한 내용
        memory_instruction = self.retrieve_memory()
        if self.warningAgent.monitor_user( self.context ):
            return makeup_response( self.warningAgent.warn_user(), "warning" )
        else:  # 요청전 context 마지막에 instruction 추가  # 과거 유사 기억을 instruction에 추가
            self.context[-1]['content'] += self.instruction + (memory_instruction if memory_instruction else "")
            return self._send_request()

    # 답변 받은 후 context에 있는 instruction 삭제 함수
    def clear_context(self):
        for idx in reversed(range(len(self.context))):
            if self.context[idx]['role'] == 'user':
                self.context[idx]['content'] = self.context[idx]['content'].split('instruction:\n')[0].strip()
                break

    def add_response_message(self, response: dict):
        """응답 메시지를 context에 추가"""
        assistant_msg = response["choices"][0]["message"]
        self.context.append({
            "role": assistant_msg["role"],
            "content": assistant_msg["content"],
            "saved": False
        })

    def get_last_response(self) -> str:
        """마지막 응답 내용을 콘솔에 출력 후 반환"""
        last_msg = self.context[-1]["content"]
        print(last_msg)
        return last_msg

    # 유사 대화를 메모리에서 검색하여 귓속말로 사용자 메시지에 삽입
    def retrieve_memory(self):
        user_message = self.context[-1]['content']
        if not self.memoryManager.needs_memory(user_message):
            return

        memory = self.memoryManager.retrieve_memory(user_message)
        if memory is not None:
            whisper = (f"[귓속말]\n{self.assistant}야! 기억 속 대화 내용이야. 앞으로 이 내용을 참조하면서 답해 줘."
                       f"얼마 전에 나누었던 대화라는 점을 자연스럽게 말해 줘.\n{memory}")
            self.add_user_message(whisper)
        else:
            return "[기억이 안 난다고 답할 것]"

    # 주기적으로 context를 저장하고 memory 구축하는 백그라운드 태스크
    def background_task(self):
        while True:
            self.save_chat()
            self.context = [{"role": v['role'], "content": v['content'], "saved": True} for v in self.context]
            self.memoryManager.build_memory()
            # time.sleep( 3600 )  # 1시간마다 반복
            time.sleep(120)  # test