import { useState } from "react"
import { useNavigate } from "react-router-dom"
import styled, {css} from "styled-components"


// Container를 태그 형태로 사용할 수 있게 됨
const Container = styled.div`
    display: flex;
`

const Button = styled.button`
    background: black;
    border-radius: 3px;
    border: 3px solid deeppink;
    color: white;
    margin: 0 1em;
    padding: 0.25em 1em;
    ${
        // props의 프라이머리가 존재한다면 css 변경
        (props) => props.primary && 
        css `
            background: deepskyblue;
            color: ivory;
        `
    }
`


export default function Videos() {

    const [text, setText] = useState("")
    const navigate = useNavigate()

    const handleChange = (e) => {
        setText(e.target.value)
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        setText("")
        //다른방법으로 이동
        navigate(`/videos/${text}`)
    }


    return (
        <div>
            Videos
            <form onSubmit={handleSubmit}>
                <input type="text" placeholder="Video id: " value={text} onChange={handleChange} />
            </form>

            <hr />
            <Container>
                <Button>기본 버튼</Button>
                <Button primary>Primary 버튼</Button>
            </Container>
        </div>

    )
}