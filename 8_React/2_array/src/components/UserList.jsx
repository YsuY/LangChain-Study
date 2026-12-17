import React from "react";
import { useEffect } from "react";



function User({user, onRemove, onToggle}) {

    useEffect(() => {
        console.log("user 설정: ", user) 
        return() => {
            console.log("user 바뀌기 전: ", user)
        }
    }, [user]) // 재실행 시 리턴 콘솔에 이전 내용, 위 콘솔에 바뀐 내용이 찍혀 나옴

    console.log("User 컴퍼넌트 실행")


    return (
        <div>
            <b style={{ cursor: "pointer", color: user.select ? "deeppink" : "black" }} 
            onClick={() => onToggle(user.id)}>{user.userid}</b> <span>({user.name} / {user.email})</span>
            <button onClick={() => onRemove(user.id)}>삭제</button>
        </div>
    )
}

function UserList({users, onRemove, onToggle}) {
    return(
        <div>
            {users.map((user) => (
                <User user={user} key={user.id} onRemove={onRemove} onToggle={onToggle}/>

            ))}
        </div>
    )
}

export default UserList