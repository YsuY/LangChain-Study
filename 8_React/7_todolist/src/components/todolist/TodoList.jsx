import styles from "./TodoList.module.css"
import AddTodo from "../addtodo/AddTodo"
import {useState, useEffect} from "react"
import Todo from "../todo/Todo"

function readTodosFromLocalStorage() {
    const todos = localStorage.getItem("todos")
    // parse: String 형태의 데이터를 자바스크립트가 이해할 수 있는 객체나 배열로 다시 되돌려주는 함수
    // 있으면 제이슨 객체 형태로 가져오고 아니면 빈 리스트로 가져옴
    return todos ? JSON.parse(todos) : [] 
}

// todo 걸러내기 -> All, Active, Completed에 따라
function getFilteredItems(todos, filter) {
    if(filter === "all") {
        return todos
    }
    // 전체 목록 todo를 돌며 아이템의 현재 상태가 선택한 탭 이름과 일치하는 것들만 배열로 반환
    return todos.filter((todo) => todo.status === filter)
}


export default function TodoList({filter}) {

    const [todos, setTodos] = useState(() => readTodosFromLocalStorage())

    // todos에 내용 추가, 저장
    const handleAdd = (todo) => setTodos([...todos, todo])

    // 삭제
    const handleDelete = (deleted) => setTodos(todos.filter((t) => t.id !== deleted.id))

    // 업데이트(status)
    const handleUpdate = (updated) => setTodos(todos.map((t) => (t.id === updated.id? updated: t)))


    // 현재 선택된 탭(filter)에 맞는 할 일 목록만 쏙 뽑아낸 결과를 filtered에 저장
    const filtered = getFilteredItems(todos, filter)

    //todos가 바뀔 때마다(업데이트 될 때 혹은 삭제될 때 등) 실행
    //상태(todos)가 바뀔 때마다 localStorage에 자동으로 저장
    // localStorage는 문자열만 저장할 수 있기 때문에 JSON.stringify(todos)로 객체 배열을 통째로 문자열로 변환
    useEffect(() => {
        localStorage.setItem("todos", JSON.stringify(todos))
    }, [todos])

    return (
        <section className={styles.container}>
            <ul className={styles.list}>
                {filtered.map((item) => (
                    <Todo key={item.id} todo={item} onUpdate={handleUpdate} onDelete={handleDelete}/>
                ))}
            </ul>
            <AddTodo onAdd={handleAdd}/>
        </section>
    )
}