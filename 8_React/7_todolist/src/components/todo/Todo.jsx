import styles from "./Todo.module.css"
import {FaTrashAlt} from "react-icons/fa"


export default function Todo({todo, onDelete, onUpdate}) {

    const {id, text, status} = todo // 받은 todo를 세 개로 나누어 저장

    // 체크박스에 체크가 되면 컴플리트, 아니면 액티브 처리
    const handleChange = (e) => {
        const status = e.target.checked ? "completed" : "active"
        // nextStatus를 업데이트 시킴
        onUpdate({ ...todo, status })
    }

    const handleDelete = () => onDelete(todo)


    return(
        <li className={styles.todo}>
            <input className={styles.checkbox} type="checkbox" id={id} checked={status === "completed"} onChange={handleChange}/>
            <label htmlFor={id} className={styles.text}>{text}</label>
                <button className={styles.button} onClick={() => handleDelete(todo)}>
                    <FaTrashAlt/>
                </button>
        </li>
    )
}   