import { createContext, useContext, useEffect, useState } from "react";


const DarkmodeContext = createContext()

function updateDarkMode(darkMode) {
    if (darkMode) {
        document.documentElement.classList.add("dark")
        localStorage.theme = "dark"
    } else {
        document.documentElement.classList.remove("dark")
        localStorage.theme = "light"
    }
}

export function DarkmodeProvider({children}) {
    const [darkMode, setDarkMode] = useState(false)
    const toggleDarkMode = () => {
        setDarkMode(!darkMode)
        updateDarkMode(!darkMode)
    }

    // 변경사항이 있으면 자동 실행
    useEffect(() => {
        // localStorage에 dark라고 저장되어 있는 경우 || 
        // 처음 방문했거나 테마를 바꾼 적이 없어 저장소에 기록이 없을 때 && 컴퓨터 운영체제가 다크모드로 설정되어 있는지 확인
        const isDark = localStorage.theme === "dark" ||
        (!("theme" in localStorage) && window.matchMedia("prefers-color-scheme:dark").matches)
        // t/f에 의해 세팅
        setDarkMode(isDark)
        updateDarkMode(isDark)
    }, [])

    // children을 거치는 것들은 전부 darkmode 적용
    return (
        <DarkmodeContext.Provider value={{darkMode, toggleDarkMode}}>
            {children}
        </DarkmodeContext.Provider>
    )
}

// 커스텀 훅 생성
export const useDarkMode = () => useContext(DarkmodeContext)