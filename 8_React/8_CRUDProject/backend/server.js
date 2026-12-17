import express from "express"
import dotenv from "dotenv"
import cors from "cors"
import mongoose from "mongoose"
import ProductRouter from "./routes/products.js"

// env파일을 읽어올 수 있도록 허용
dotenv.config()

// Express 애플리케이션 인스턴스 생성
const app = express()

// env 파일에 적어놓은 PORT 불러오기 || 없으면 5000번
const PORT = process.env.PORT || 5000
//env 파일에 적어놓은 몽고디비 연결 주소 -> MONGODB_URI 불러오기
const MONGODB_URI = process.env.MONGODB_URI

// cors : 서로다른 포트끼리 데이터를 주고 받을 수 있게 함 / 프론트엔드와 백엔드의 포트가 다를 때 데이터 교환을 허용
app.use(
    cors({
        // 허용할 주소
        origin: "http://localhost:5173",
        // 서버가 허용할 HTTP 요청 메서드(방식)를 지정
        methods: ["GET", "POST", "PUT", "DELETE"],
        //허용할 HTTP 요청 헤더 지정
        allowedHeaders: ["Content-Type"]
    })
)

// Express에서 클라이언트가 보낸 JSON 형태의 요청 본문을 서버가 읽을 수 있도록 변환해 주는 미들웨어
app.use(express.json())

// 기본 루트('/') 경로로 GET 요청이 왔을 때 응답을 보내는 라우터
app.get("/", (req, res) => {
    res.send("Node.js CRUD API서버가 정상 실행 중입니다")
})

//라우트
//api/products로 시작하는 주소로 요청을 보낼 때, 그 요청을 처리할 전용 라우터(ProductRouter)로 연결(토스)해 주는 미들웨어 설정
app.use("/api/products", ProductRouter)

const startServer = async() => {
    try {
        // MongoDB와 백엔드 서버를 연결하고 연결 성공 여부를 확인
        // .env 파일에 적어둔 데이터베이스 주소(MONGODB_URI)를 사용해 MongoDB 서버와 연결, 비동기 작업이라 await 사용
        await mongoose.connect(MONGODB_URI)
        console.log("MongoDB 연결 성공")
        app.listen(PORT, () => {
            console.log("서버 실행 중...")
        })

    } catch(error) {
        console.error("서버 시작 실패: ", error)
        // 자동으로 서버 종료 시킴
        process.exit(1)
    }
}

startServer()