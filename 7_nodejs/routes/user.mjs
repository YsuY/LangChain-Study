import express from "express"
const router = express.Router() // router 객체 생성

// http://127.0.0.1:3000/users (GET)
router.get("/", (req, res) => {
    res.status(200).send("GET: /users 회원정보 보기")
})

// http://127.0.0.1:3000/users (POST)
router.post("/", (req, res) => {
    res.status(201).send("POST: /users 회원가입")
})

// http://127.0.0.1:3000/users (PUT)
router.put("/:id", (req, res) => { // 어던 걸 수정 받을지 정해야 하므로 /users/:id
    res.status(201).send("PUT: /users/:id 정보 수정")
})

// http://127.0.0.1:3000/users (DELTE)
router.delete("/:id", (req, res) => {
    res.status(200).send("DELTE: /users:id 회원탈퇴")
})

export default router //ES6 파일 내보내기 방법
