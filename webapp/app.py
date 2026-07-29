# app.py
from flask import Flask, render_template, request  # Flask 객체 load

app = Flask(__name__)     # Flask 객체 생성

@app.route('/', methods=['GET', 'POST'])# 기본 주소에 대한 route 함수
def index():
    if request.method == 'GET':
        print(request.args.get("user"))
        user = request.args.get("user")

    elif request.method == 'POST':
        # user = request.form['user']  # 전달받은 name이 user인 데이터
        print(request.form.get('user'))  # 안전하게 가져오려면 get
        user = request.form.get('user')

    return render_template('index.html', user= user,
                           data={'level':60, 'point':360, 'exp':45000})

if __name__ == '__main__':  # 파이썬 파일을 직접 실행했을 때만 아래 코드를 실행하겠다는 의미
    # host='0.0.0.0' -> 모든 client로부터 요청 수신 하겠다.
    # port='8080' -> 현재 server의 8080 port 사용
    app.run(host='0.0.0.0', port='8080', debug=True)  # Application Server 실행