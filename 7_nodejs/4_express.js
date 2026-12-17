/*
    Express
    - node.js 환경에서 가장 널리 사용되는 웹 애플리케이션 프레임워크
    - 서버를 쉽고 빠르게 구축할 수 있도록 다양한 기능을 제공
    - 기본적인 HTTP 모듈보다 훨씬 간단하게 라우팅 처리, 요청/응답 객체 관리, 미들웨어 설정, 정적 파일 제공, 템플릿 엔진 연결 등을 할 수 있어 개발 생산성을 크게 높여줌
    - 설치 : npm install express
             npm i express

    라우팅
    - 클라이언트가 어떤 URL과 HTTP 메서드(GET, POST)로 요청을 보냈을 때 그 요청을 어떤 코드가 처리할지 연결해주는 규칙

    미들웨어
    - 요청(request)과 응답(response) 사이에서 중간에 실행되는 함수
    - 클라이언트의 요청을 직접 처리하기보다는 가공/검사/추가 작업을 담당하는 역할을 함
    - 요청 로그를 남기거나 JSON 데이터를 파싱하거나 로그인 여부를 검사하거나, 에러를 처리하는 기능들이 모두 미들웨어

    정적파일
    - 서버에서 별도의 처리 없이 그대로 클라이언트에게 전달되는 파일
    - CSS, HTML, JavaScript, 이미지, 폰트 파일 등이 대표적임
    - 사용자의 요청이 들어오면 서버는 내용을 가공하지 않고 저장된 그대로 응답

    EJS
    - EJS(Embedded JavaScript)는 HTML 안에 JavaScript 코들르 삽입해 서버 데이터를 동적으로 렌더링할 수 있게 해주는 node.js용 템플릿 엔진
    - <%=%>, <% %> 안에서 로직을 작성하여 사용
        npm i ejs로 설치

        1. username의 값을 출력
        <h1><%=username%></h1> 

        2. 조건문
        <%
            if(isLogin) {
        %>      // 자바스크립트 안에 html 코드가 들어갈 수 없기 때문에 자바 코드를 먼저 닫아줌
        <p>로그인 상태입니다.</p>
        <%      // 자바스크립트 코드 재실행
            }else{
        %>
        <p>로그인이 필요합니다.</p>
        <%
            }   // 열어둔 html 코드 닫기
        %>

        3. 반복문
        <%
            users = ['김사과', '반하나', '오렌지']
        %>
        <ul>
        <%
            for(let i=0; i<users.length; i++){}
        %>
            <li><%=users[i]%></li>
        <%
            }
        %>
        </ul>

        - forEach로 배열 반복
        <ul>
        <% users.forEach(user => { %>
            <li><%=users%></li>
        <%})%>
        </ul>

    템플릿 엔진
    - HTML과 데이터를 결합해 동적인 화면을 만들어주는 도구 
    - 서버에서 전달한 값을 HTML 안에 삽입해 최종 페이지를 생성하며 반복문/조건문 같은 로직도 템플릿 내부에서 처리할 수 있음

    
    render : ejs 같은 템플릿을 완성된 HTML로 만들어서 보내는 것
    send : 데이터를 그대로 보내는 것

    프론트를 구축하지 않고도 사이트를 활용해 환경 구축을 할 수 있음
    https://www.postman.com/
*/
const express = require("express") // 파이썬의 import라 생각하면 됨
const path = require("path")
const app = express() // 변수를 지정해 express 객체를 만들어줌
const port = 3000

//미들웨어 등록
// app.use(express.static('public')) // root에서 접근 
app.use("/static", express.static('public')) //http://127.0.0.1:3000/static/spring.png로 접근
// post 데이터 전송
app.use(express.urlencoded({extended: true}))

//EJS 설정
app.set("view engine", "ejs") //html을 써서 서버 렌더링을 하는데 그걸 ejs로 한다는 의미
//EJS 페이지 위치 연결
// __dirname : 현재 디렉토리 불러옴 
app.set("views", path.join(__dirname, "view")) 


app.get("/", (req, res) => {
    res.send("Hello Express")
})

app.get("/hello", (req, res) => { //"/hello" : 주소
    res.render("hello", {name: "김사과"}) // hello : hello.ejs 파일명
})

app.get("/submit", (req, res) => {
    res.render("submit")
})

app.post("/submit", (req, res) => { 
    const {name, age} = req.body // name으로만 받기 때문에 req.body로 분해해서 저장
    console.log("name: ", name)
    console.log("age: ", age)
    res.send("post로 호출!") //send : 사용자에게 보냄
}) // 주소창에 직접 입력하면 출력 텍스트가 보이지 않음. 폼을 통해 호출해야 함

app.listen(port, () => {
    console.log("서버 실행 중")
})
