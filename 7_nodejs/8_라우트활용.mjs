import express from "express"
import userRouter from './routes/user.mjs';

const app = express()
app.use(express.json())

app.use("/users", userRouter) //./users로 작성했기 때문에 127.0.0.1:3000/user로 접근


app.listen(3000, () => {
    console.log("서버 실행 중")
})