from common import client, model, makeup_response
import json
import requests
from pprint import pprint
from tavily import TavilyClient
import os

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# 지역별 중고거래 장소 안내용 데이터입니다. 변수명은 기존 코드와의 호환을 위해 유지합니다.
global_lat_lon = {
    "서울": [37.57, 126.98],
    "경기": [37.44, 127.55],
    "인천": [37.46, 126.71],
    "부산": [35.18, 129.08],
    "대구": [35.87, 128.60],
    "대전": [36.35, 127.38],
    "광주": [35.16, 126.85],
    "울산": [35.54, 129.31],
    "세종": [36.48, 127.29],
    "강원": [37.86, 128.31],
    "충북": [36.79, 127.66],
    "충남": [36.62, 126.85],
    "전북": [35.69, 127.24],
    "전남": [34.90, 126.96],
    "경북": [36.63, 128.96],
    "경남": [35.44, 128.24],
    "제주": [33.43, 126.58],
}

# 상담 유형 키워드입니다. 변수명은 기존 코드와의 호환을 위해 유지합니다.
global_currency_code = {
    "가격": "PRICE",
    "시세": "PRICE",
    "네고": "NEGOTIATION",
    "흥정": "NEGOTIATION",
    "환불": "REFUND",
    "신고": "REPORT",
    "사기": "FRAUD",
    "차단": "BLOCK",
    "거래장소": "PLACE",
    "택배": "DELIVERY",
}

def get_celsius_temperature(**kwargs):
    location = kwargs["location"]
    lat_lon = global_lat_lon.get(location, None)

    if lat_lon is None:
        return (
            f"{location} 지역은 제가 정확한 위치 정보를 확인하지 못했습니다. "
            "거래는 사람 많은 장소, CCTV가 있는 장소, 밝은 시간대를 추천드립니다."
        )

    lat = lat_lon[0]
    lon = lat_lon[1]

    print("location:", location)
    print("lat_lon:", lat, lon)

    return (
        f"{location} 근처 거래라면 지하철역, 주민센터, 경찰서 앞, 편의점처럼 "
        "사람이 많고 찾기 쉬운 장소를 추천드립니다. "
        "고가 상품은 앱 밖 결제나 선입금 요청을 조심해 주세요."
    )

def get_currency(**kwargs):
    currency_name = kwargs["currency_name"]
    currency_name = currency_name.replace("상담", "").strip()

    matched_code = None
    for keyword, code in global_currency_code.items():
        if keyword in currency_name:
            matched_code = code
            break

    if matched_code == "PRICE":
        return (
            "중고 시세는 같은 모델명, 사용 기간, 구성품, 흠집 여부를 함께 비교해 보시는 게 좋습니다. "
            "최근 판매 완료 가격을 기준으로 조금 여유 있게 올리면 협상이 편합니다."
        )

    if matched_code == "NEGOTIATION":
        return (
            "가격 협상은 정중하게 가능 금액을 먼저 제안해 보세요. "
            "무리한 네고가 반복되면 거래를 천천히 진행하셔도 됩니다."
        )

    if matched_code == "REFUND":
        return (
            "개인 간 중고거래는 환불 기준이 상황마다 다를 수 있습니다. "
            "상품 설명, 채팅 내역, 하자 고지 여부를 먼저 확인해 주세요."
        )

    if matched_code == "REPORT":
        return (
            "신고가 필요한 상황이라면 채팅 내역과 결제 기록을 보관해 주세요. "
            "상담직원 연결이 필요하시면 010-1111-1111로 문의해 주세요."
        )

    if matched_code == "FRAUD":
        return (
            "사기 의심 상황이면 추가 송금은 멈추고 앱 밖 결제는 피해주세요. "
            "대화 내용과 입금 기록을 보관한 뒤 신고/차단을 진행해 주세요."
        )

    if matched_code == "BLOCK":
        return (
            "불쾌하거나 위험한 대화가 이어지면 상대방을 차단하고 신고하실 수 있습니다. "
            "채팅 내역은 증빙을 위해 삭제하지 않는 편이 좋습니다."
        )

    if matched_code == "PLACE":
        return (
            "거래 장소는 밝고 사람이 많은 곳이 좋습니다. "
            "고가 상품은 지하철역, 편의점, 경찰서 앞처럼 안전한 장소를 추천드립니다."
        )

    if matched_code == "DELIVERY":
        return (
            "택배 거래는 송장 확인 전 선입금이나 외부 링크 결제를 조심해 주세요. "
            "가능하면 앱 안에서 대화와 거래 기록을 남겨 주세요."
        )

    return (
        "중고거래 상담은 상품 상태, 가격, 거래 방식, 상대방의 행동을 함께 보면 더 정확히 안내할 수 있습니다. "
        "어떤 상황인지 조금만 더 알려주세요."
    )

def search_internet(**kwargs):
    print("search_internet", kwargs)

    search_query = kwargs["search_query"]
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return (
            "현재 인터넷 검색 API 키가 없어 실시간 검색은 어렵습니다. "
            "상품명, 모델명, 상태를 알려주시면 일반적인 중고거래 기준으로 안내드리겠습니다."
        )

    answer = tavily.search(
        query=f"중고거래 {search_query}",
        include_answer=True
    )["answer"]

    print("answer:", answer)
    return answer

tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_celsius_temperature",
                    "description": "지역명을 기준으로 중고거래 장소와 안전거래 주의사항을 안내할 때 사용합니다.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "location": {
                                "type": "string",
                                "description": "거래 지역명입니다. e.g. 서울, 경기, 인천, 부산",
                            }
                        },
                        "required": ["location"],
                    },
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_currency",
                    "description": "가격, 시세, 네고, 환불, 신고, 사기, 차단, 택배 거래 등 중고거래 상담 유형을 안내할 때 사용합니다.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "currency_name": {
                                "type": "string",
                                "description": "사용자가 문의한 중고거래 상담 내용 또는 키워드입니다. e.g. 가격 상담, 환불 문의, 사기 신고",
                            }
                        },
                        "required": ["currency_name"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "search_internet",
                    "description": "특정 상품의 최신 중고 시세, 안전거래 공지, 거래 관련 최신 정보처럼 인터넷 검색이 필요할 때 사용합니다.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "search_query": {
                                "type": "string",
                                "description": "인터넷 검색에 사용할 검색어입니다. e.g. 아이폰 13 중고 시세, 당근 거래 사기 예방",
                            }
                        },
                        "required": ["search_query"],
                    }
                }
            }
        ]

class FunctionCalling:

    def __init__(self, model):
        self.available_functions = {
            "get_celsius_temperature": get_celsius_temperature,
            "get_currency": get_currency,
            "search_internet": search_internet,
        }
        self.model = model


    def analyze(self, user_message, tools):
        try:
            response = client.chat.completions.create(
                    model=model.basic,
                    messages=[{"role": "user", "content": user_message}],
                    tools=tools,
                    tool_choice="auto",
                )
            message = response.choices[0].message
            message_dict = message.model_dump()
            pprint(("message_dict=>", message_dict))
            return message, message_dict
        except Exception as e:
            print("Error occurred(analyze):", e)
            raise ValueError(f"[analyze 오류입니다]:{e}")


    def run(self, analyzed, analyzed_dict, context):
        context.append(analyzed)
        tool_call = analyzed_dict["tool_calls"][0]
        function = tool_call["function"]
        func_name = function["name"]
        func_to_call = self.available_functions[func_name]
        try:
            func_args = json.loads(function["arguments"])
            func_response = func_to_call(**func_args)
            context.append({
                "tool_call_id": tool_call["id"],
                "role": "tool",
                "name": func_name,
                "content": str(func_response)
            })
            return client.chat.completions.create(model=self.model, messages=context).model_dump()
        except Exception as e:
            print("Error occurred(run):", e)
            return makeup_response("[run 오류입니다]")
