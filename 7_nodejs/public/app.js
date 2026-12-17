// const { render } = require("ejs")

// const memoInput = document.getElementById("memoInput")
// const addBtn = document.getElementById("addBten")
// const memoList = document.getElementById("memoList")

// async function loadMemos() {
//     try {
//         const response = await fetch("/memos")
//         // 응답 : json으로 받아옴, 자바스크립트의 객체 타입으로 바꿔줌(~.으로 사용가능)
//         const data = await response.json()
//         renderMemos(data.memos)

//     } catch (error) {
//         console.log("메모 조회 실패", error)
//     }
// }

// // 객체를 파싱할 수 있게 만들어줌
// function renderMemos(memos) {
//     memoList.innerHTML = ""
//     memos.forEach((memo) => {
//         const li = document.createElement("li")
//         li.className = "memo-item"
//         li.innerHTML = `
//             <span>${memo.text}</span>
//             <div class="memo-buttons">
//                 <button>수정</button>  <button>삭제</button> 
//             </div>
//         `
//         memoList.appendChild(li)
//     })

// }

// loadMemos()

const memoInput = document.getElementById("memoInput")
const addBtn = document.getElementById("addBtn")
const memoList = document.getElementById("memoList")


// 메모 불러오기

async function loadMemos() {
    try {
        const response = await fetch("/memos")
        const data = await response.json()
        renderMemos(data.memos)
    }catch(error){
        console.log("메모 조회 실패: ", error)
    }
}

// 메모 추가하기
addBtn.addEventListener("click", async() => { // 다른 사람이 메모를 누를 수도 있는데 인터넷 환경 등의 이유로 타인이 기다려야 되는 상황이 발생 -> 비동기
    const text = memoInput.value.trim()
    if(!text) {
        alert("메모를 입력하세요")
        return
    }

    try {
        const response = await fetch("/memo", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({text})
        })
        const data = await response.json()
        memoInput.value = ""
        renderMemos(data.memos)

    }catch (error) {
        console.log("메모 추가 실패", error)
    }
})

function renderMemos(memos) {
    memoList.innerHTML = ""

    memos.forEach((memo) => {
        const li = document.createElement("li") // <li></li>
        li.className = "memo-item"  // <li class="memo-item"></li>
        li.innerHTML = `
            <span>${memo.text}</span>
            <div class="memo-buttons">
                <button onclick="editMemo('${memo._id}')">수정</button> <button onclick="deleteMemo('${memo._id}')">삭제</button>
            </div>
        `
        memoList.appendChild(li)
    })
}


// 메모 삭제 
async function deleteMemo(id) {
    const check = confirm("정말 삭제하시겠습니까?")  // confirm 예, 이니오를 띄움
    //console.log(check)
    //console.log(id)
    if(!check) return

    try {
        const response = await fetch(`/memos/${id}`, {
            method: "DELETE"
        })
        const data = await response.json()
        renderMemos(data.memos)
    }catch(error){
        console.log("메모 삭제 실패: ", error)
    }
}


// 메모 수정

async function editMemo(id) {
    const newText = prompt("수정할 내용을 입력하세요") // prompt : 내용을 입력 받음, 잘 사용하지 않음
    //console.log(newText)
    //console.log(id)

    if(!newText || newText.trim() === "") return // 앞 뒤 공백 제거 후 입력값이 비었는지 검사
    try {
        const response = await fetch(`/memos/${id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({text : newText}) // 객체 만들 때는 : 사용 (키:값)
        })
        loadMemos() // 전체 메모 출력, renderMEmo 사용 시 수정된 부분만 부분 출력
    } catch (error) {
        console.log("메모 수정 실패: ", error)
    }
}


loadMemos()