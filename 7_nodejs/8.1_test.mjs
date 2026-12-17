import express from "express"
import postsRouter from "./routes/posts.mjs"

const app = express()
app.use(express.json())
app.use("/posts", postsRouter)

app.listen(3000, () => {
    console.log("서버 실행 중")
})