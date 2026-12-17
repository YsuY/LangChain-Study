import React, { useEffect, useState } from "react";

export default function Products() {

    // 목록 불러오는 로딩
    const [loading, setLoading] = useState(false)
    // 기본상품보기 체크 여부 / 기본값: 체크 안 함(false)
    const [checked, setChecked] = useState(false)
    // 에러 여부
    const [error, setError] = useState()
    // 빈배열
    const [products, setProducts] = useState([])
    
    const handleChange = () => setChecked((prev) => !prev) // t면 f로, f면 t로 바꿔줌

    useEffect(() => {
        // false인 로딩을 true로 바꿈
        setLoading(true)
        // 에러는 아무것도 들어가있지 않음
        setError(undefined)
        // products.json 내용 가져오기 후 삼항연산(check가 트루라면 sale_products.json/폴스라면 products.json) 
        // 이후 내용을 잘 받아오면 .json 형태, 객체 형태로 반환
        fetch(`data/${checked ? "sale_" : ""}products.json`)
        .then((res) => res.json())
        .then((data) => { // 잘 받아왔다면 콘솔 출력, 비어있는 셋프로덕트에 데이터 삽입
            console.log("네트워크에서 데이터를 잘 불러옴")
            setProducts(data)
        })
        .catch((e) => setError("에러가 발생함!")) // 원래 언디파인드 삽입되어있음
        .finally(() => setLoading(false))
    
    return () => {
        console.log("데이터 처리 완료")
    }
    }, [checked])

    // loading이 트루라면 P태그 출력
    if(loading) return <p>Loading 중...</p>
    // error가 트루라면 p태그 출력
    if(error) return <p>{error}</p>


    return (
        <>
            <input id="checkbox" type="checkbox" checked={checked} value={checked} onChange={handleChange}/>
            <label htmlFor="checkbox">세일상품보기</label>
            <ul>
                {products.map((products) => (
                <li key={products.id}>
                    <article>
                        <h3>{products.name}</h3>
                        <p>{products.price}</p>
                    </article>
                </li>
                ))}
            </ul>
        </>
    )
}