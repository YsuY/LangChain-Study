import { useState } from "react"
import "./App.css"
import Header from "./components/header/Header"
import TodoList from "./components/todolist/TodoList"
import { DarkmodeProvider } from "./context/DarkmodeContext.jsx"



const filters = ['all', 'active', 'completed']


function App() {
  const [filter, setFilter] = useState(filters[0])

  return (
    <DarkmodeProvider>
      <Header filters={filters} filter={filter} onFilterChange={setFilter} />
      <TodoList filter={filter}/>
    </DarkmodeProvider>
  )
}

export default App