import React from "react";
import { useEffect } from "react";
import { useState } from "react";
import { createContext } from "react";

//외부에서 공용으로 사용 가능한 변수(통로 개설)
export const DarkModeContext = createContext()

// export function : 내보내기가 되는 함수
// {children}에 나중에 컴포넌트를 보냄 => 
// <DarkModeContext.Provider>로 감싸놨기 때문에 저 안에있는 컴포넌트(자식 태그, 컴퍼넌트)는 영향을 받게 됨
export function DarkModeProvider({children}) {

    //새로고침해도 유지되는 초기 상태값 정의
    // 로컬스토리지는 무조건 문자열로 저장
    const [darkMode, setDarkMode] = useState(() => {
        const savedDarkMode = localStorage.getItem("darkMode")
        return savedDarkMode === "true"
    })

    const toggleDarkMode = () => {
        setDarkMode((prevDarkMode) => !prevDarkMode)
    }

    // 상태가 바뀔 때마다 css, 저장소 업데이트
    useEffect(() => {
        localStorage.setItem("darkMode", String(darkMode))
        // 실제 CSS를 바꿔줌
        document.documentElement.classList.toggle("dark", darkMode)
    })

    // 다같이 사용할 수 있게 배포
    return (
        <DarkModeContext.Provider value={{darkMode, toggleDarkMode}}>
            {children}
        </DarkModeContext.Provider>
    )
}