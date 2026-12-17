// npm i bcrypt 다운

import bcrypt from "bcrypt"

// 사용자 비밀번호
const password = "apple1004"

// 10번 반복
const slatRounds = 10

// 비밀번호 해시화
async function hashPassword(password) {
    // (사용자 비밀번호, 반복횟수) 해시화
    const hashed = await bcrypt.hash(password, slatRounds)
    console.log("해시된 비밀번호: ", hashed)
    return hashed
}

// 비밀번호 검증
async function verifyPassword(inputPassword, hashedPassword) {
    // (inputPassword, hashedPassword) : 입력받은 비밀번호, 해시화된 비밀번호 
    // compare : bcrypt 라이브러리 메서드/ true or false로 값 비교해서 결과 받음
    // ==로 비교 시 값이 다름
    const isMatch = await bcrypt.compare(inputPassword, hashedPassword)
    console.log("비밀번호 일치 여부: ", isMatch)
    return isMatch
}

async function runExample() {
    const hashed = await hashPassword(password)
    await verifyPassword("banana1004", hashed)
    await verifyPassword("apple1004", hashed)
}

runExample()
// 비밀번호 해시화 실행 결과 ->
// 해시된 비밀번호:  $2b$10$IsYgPYgFFZq6W9fEuyiCeOEMWgAeXRvPiu/6zCAvtlHQiRQRTA8WK
// 위에서 생성한 사용자 비밀번호 애플1004를 넣을 시 항상 위의 해시된 비밀번호가 나옴


// 비밀번호 일치 여부 -> banana1004 삽입 시 false
// 비밀번호 일치 여부 -> apple1004 삽입 시 true