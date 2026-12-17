import React, { useCallback, useMemo, memo, useReducer } from "react";
import personReducer from "./person_reducer";

function App() {


  const initialPerson = {
    name: "김사과",
    title: "사원",
    mentors: [
      {
        name: "반하나",
        title: "프로젝트 매니저",
      },
      {
        name: "오렌지",
        title: "시니어 프로그래머",
      }
    ]
  }

  //reducer 적용(1. 상태를 변경하는 함수로 연결, 2.초기 상태값/변경될 객체로 연결)
  // person: 현재 상태 객체
  // dispatch: 상태 변경 요청하는 함수, () 형태로 사용 가능
  const [person, dispatch] = useReducer(personReducer, initialPerson)


  const handleAdd = useCallback(() => { //handleAdd를 멘토 추가하기 버튼에 추가
    const name = prompt("멘토의 이름을 입력하세요")
    const title = prompt("멘토의 이름을 입력하세요")
    // dispatch를 함수처럼 사용하면 personReducer로 연결되서 사용됨
    dispatch({ type: "added", name, title })
  })

  const handleUpdate = useCallback(() => {
    const prev = prompt("변경 이전의 멘토 이름을 입력하세요")
    const title = prompt("변경 이후의 멘토 이름을 입력하세요")
    dispatch({ type: "updated", prev, title })
  })

  const handleDelete = useCallback(() => { // handleDelete를 멘토 삭제하기 버튼에 추가
    const name = prompt("삭제할 멘토 이름을 입력하세요")
    dispatch({ type: "deleted", name })
  })


  return (
    <>
      <div>
        <h1>
          {person.name} {person.title}
        </h1>
        <p>{person.name}의 멘토는: </p>
        <ul>
          {person.mentors.map((mentor, index) => (
            <li key={index}>
              {mentor.name} ({mentor.title})
            </li>
          ))}
        </ul>
        <Button text="멘토 추가하기" onClick={handleAdd}>멘토 추가하기</Button>
        <Button text="멘토 이름 바꾸기" onClick={handleUpdate}>멘토 이름 바꾸기</Button>
        <Button text="멘토 삭제하기" onClick={handleDelete}>멘토 삭제하기</Button>
      </div>
      <hr />

    </>
  )
}


function calculate() {
  for (let i = 0; i < 10000; i++) {
    console.log("😛")
  }
  return 10000
}

const Button = memo(({ text, onClick }) => {
  console.log("Button", text, "랜더링 되었음!")
  const result = useMemo(() => calculate(), [])
  return (
    <button onClick={onClick} style={{
      backgroundColor: "deepskyblue", color: "white", borderRadius: "20px",
      margin: "0.4rem", padding: "20px"
    }}>{`${text} ${result}`}</button>
  )
})

export default App


