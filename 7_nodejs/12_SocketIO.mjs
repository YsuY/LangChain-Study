import express from "express"
// http에서 웹서버를 만드는 것
import { createServer } from "http"
// 소켓 사용할 수 있는 서버 임포트
import { Server } from "socket.io"
import path from "path"
import { fileURLToPath } from "url"
import { Socket } from "dgram"


const app = express()
const server = createServer(app)
// 위에서 const한 것들에 socket.io를 넣어 사용
const io = new Server(server)

// socketIO 설치 : npm i socket.io
// 소켓 공식 사이트 : socket.io => https://socket.io/

//es6로 만들 시 이런 코드(디렉토리 네임 사용 불가)로 연결 안 됨, 직접 만들어 사용해야 함
const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)

app.use(express.static(path.join(__dirname, "public")))

// 사용자의 정보를 담을 객체
const users = {}
// 이벤트와 연결시켜줌 : on
// 연결이 되면 사용자가 들어옴(핸드쉐이크)
io.on("connection", (socket) => {
    console.log("사용자가 연결되었음")

    //  {nickname, channel} : 객체로 받음
    socket.on("join", ({ nickname, channel }) => {
        socket.nickname = nickname
        socket.channel = channel
        // user에 {nickname, channel} 저장
        users[socket.id] = { nickname, channel }
        socket.join(channel)
        //console.log(socket.id)
        const msg = { user: "system", text: `${nickname}님이 입장했습니다` }
        console.log("nickname: ", nickname, "channel: ", channel)
        // 서버가 사용자 쪽에 이벤트를 발생시킬 수 있음
        // 접속한 모든 사용자에게 메세지라는 이벤트를 발생시킴
        //io.emit("message", msg)
        io.to(channel).emit("message", msg)
        updateUserList()
    })

    // chat 이벤트 연결
    socket.on("chat", ({ text, to }) => {
        // 누가 보낸 채팅인지 id로 확인
        const sender = users[socket.id]
        if (!sender) return
        const payload = { user: sender.nickname, text }
        if (to) {
            const receiverSocket = Object.entries(users).find(
                ([id, u]) => u.nickname === to)?.[0]
            if (receiverSocket) {
                io.to(receiverSocket).emit("Whisper", payload)
                socket.emit("Whisper", payload)
            }
        } else {
            //io.emit("message", payload)
            io.to(sender.channel).emit("message", payload)
            //console.log("sender: ", sender, "payload: ", payload)
            console.log("sender.channel: ", sender.channel, "payload: ", payload)
        }
    })

    socket.on("changeChannel", ({ newChannel }) => {
        const oldChannel = socket.channel
        const nickname = socket.nickname
        socket.leave(oldChannel)
        io.to(oldChannel).emit("message", {
            user: "system",
            text: `${nickname}님이 ${newChannel} 채널로 이동했습니다`
        })
        socket.channel = newChannel
        users[socket.id].channel = newChannel
        socket.join(newChannel)
        const joinMsg = { user: "system", text: `${nickname}님이 입장했습니다` }
        io.to(newChannel).emit("message", joinMsg)
        updateUserList()
    })


    // 사용자가 나갈 때
    socket.on("disconnect", () => {
        const user = users[socket.id]
        if(user) {
            const msg = {user: "system", text: `${user.nickname}님이 퇴장했습니다`}
            io.to(user.channel).emit("message", msg)
            delete users[socket.id]
        }
        //console.log("사용자가 퇴장함")
        updateUserList()
    })

    // 접속자 목록 보이는 함수 만들기
    // 사람이 들어올 때, 나갈 때, 채널 바꿀 때마다  users 객체 업데이트 시킴 -> 해당 함수에 updateUserList() 넣기
    function updateUserList() {
        const userList = Object.values(users)
        //console.log(userList)
        // 서버에 이벤트 발생시키기
        io.emit("userList", userList)
    } 
})



server.listen(3000, () => {
    console.log("서버 실행 중...")
})