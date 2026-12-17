import {useState, useEffect} from "react";
//데이터 로직 담당

export default function useProducts({ salesOnly }) {
    // useEffect를 가져다 프로덕트훅에 사용
    const [loading, setLoading] = useState(false)
    // 에러 여부
    const [error, setError] = useState()
    // 빈배열
    const [products, setProducts] = useState([])

    useEffect(() => {
        // false인 로딩을 true로 바꿈
        setLoading(true)
        // 에러는 아무것도 들어가있지 않음
        setError(undefined)

        fetch(`data/${salesOnly ? "sale_" : ""}products.json`)
            .then((res) => res.json())
            .then((data) => {
                console.log("네트워크에서 데이터를 잘 불러옴")
                setProducts(data)
            })
            .catch((e) => setError("에러가 발생함!"))
            .finally(() => setLoading(false))

        return () => {
            console.log("데이터 처리 완료")
        }
    }, [salesOnly])

    return {loading, error, products }

}