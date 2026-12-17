/* 
    파일 입출력
    fs(File System) 모듈을 사용해서 파일을 읽고 쓰는 작업을 수행

    동기 : 에러처리 x (try ~ catch문 사용해야 함)
    비동기 : 기본적으로 에러 처리가 되어 있음, 순서가 달라질 수 있음
*/
const fs = require("fs")

// 동기 방식으로 파일 읽기
const data = fs.readFileSync("./example1.txt", "utf8") //Sync : 동기 방식
console.log("파일 내용: ", data)

// 비동기 방식으로 파일 읽기
fs.readFile("exeample2.txt", "utf8", (err, data) => {
    if(err) {
        console.log("파일 읽기 실패 : ", err)
        return
    }
    console.log("파일 내용 : ", data)
}) // readFile : 비동기 방식 / 콜백으로 등록(err, data) 자리 순서 에러, 성공

// 동기 방식으로 파일 쓰기
fs.writeFileSync("output1.txt", "이 내용이 파일에 저장됩니다. 동기방식!")
console.log("파일 저장 완료(동기)")

// 비동기 방식으로 파일 쓰기
fs.writeFile("output2.txt", "비동기 방식으로 저장합니다.", (err) => {
    if(err) {
        console.log("저장 실패: ", err)
    }
    console.log("파일 저장 완료(비동기")
})

// 비동기 방식으로 파일에 내용 추가
fs.appendFile("output2.txt", "\n새로운 줄이 추가됩니다.", (err) => {
    if(err) throw err // throw err : 일부러 에러 발생시킴
    console.log("내용 추가 완료")
})

// 비동기 방식으로 파일 삭제하기
fs.unlink("output2.txt", (err) => {
    if(err) throw err
    console.log("파일 삭제 완료")
})