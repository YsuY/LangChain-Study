// npm i jsonwebtoken 다운하기
import jwt from "jsonwebtoken"

//비밀 키 생성
const secretKey = "!@#$%^&*()" // 비밀키, 공개하면 안 됨

// 토큰 생성
const token = jwt.sign( // jwt.sign : 토큰을 만들어주는 함수, (페이로드, 비밀키, 옵션)
    { userid: "apple", role: "admin"},
    secretKey,
    { expiresIn : "1h"} // 1시간 뒤 만료
)
console.log("생성된 토큰: ", token)
// 실행 시 ->생성된 토큰:  eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyaWQiOiJhcHBsZSIsI
// nJvbGUiOiJhZG1pbiIsImlhdCI6MTc4Mjk1NTQzNywiZXhwIjoxNzgyOTU5MDM3fQ.SNJlQAvHTlVGfDLMKR
// QUacZ9K1UtQH2sea9TGk1-He

// 토큰 검증
try{
    const decoded = jwt.verify(token, secretKey) // verify : 토큰 검사/해석
    console.log("검증된 토큰 내용: ", decoded)
} catch(error) {
    console.log("토큰 검증 실패: ", error.message)
}
// 실행 시 -> 검증된 토큰 내용:  
// { userid: 'apple', role: 'admin', iat: 1782955583, exp: 1782959183 }