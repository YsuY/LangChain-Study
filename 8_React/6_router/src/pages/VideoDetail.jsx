import { useParams } from "react-router-dom"
// useParams : 현재 URL에 적혀있는 가변적인 값(파라미터)을 빼오고 싶을 때

export default function VideoDetail() {
    
    // 넘어온 키 값이 videoId와 일치해야함
    const {videoId} = useParams()
    
    return(
        <div>
            VideoDetail {videoId}
        </div>
    )
}