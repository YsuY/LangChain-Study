import { useState } from "react"
import "./App.css"
import { useEffect } from "react"

// 백엔드 API 서버와 통신할 기본 주소(URL)를 전역 변수로 선언
const API_URL = "http://127.0.0.1:5000/api/products"

export default function App() {

  // 상품 목록 데이터를 저장할 상태 (기본값 빈 배열)
  const [products, setProducts] = useState([])
  // 입력 폼의 상품명(name)을 관리할 상태
  const [name, setName] = useState("")
  // 입력 폼의 가격(price)을 관리할 상태
  const [price, setPrice] = useState("")
  // 현재 수정 중인 상품의 ID를 관리할 상태 (수정 모드가 아니면 null)
  const [editingId, setEditingId] = useState(null)
  // 데이터 로딩 중인지 여부를 관리할 상태 (로딩 스피너나 안내 문구용)
  const [loading, setLoading] = useState(false)
  // 에러 발생 시 에러 메시지를 저장할 상태
  const [error, setError] = useState("")

  const fetchProducts = async () => {
    try {
      // 데이터 요청 시작 시 로딩 상태를 true로 켜고, 이전 에러 초기화
      setLoading(true)
      setError("")

      // API 서버로 GET 요청 전송
      const response = await fetch(API_URL)

      // 응답 상태가 정상(200번대)이 아니라면 에러 발생시키기
      if (!response.ok) {
        throw new Error("상품 목록을 불러오지 못했습니다")
      }

      // 응답받은 데이터를 JSON 형태로 변환
      const data = await response.json()
      // 변환된 상품 목록 데이터를 products 상태에 저장
      setProducts(data)
    } catch (error) {
      // 에러 발생 시 콘솔에 출력하고, 에러 메시지를 state에 저장
      console.error(error)
      setError(error.message)
    } finally {
      // 성공하든 실패하든 마지막에 로딩 상태를 false로 종료
      setLoading(false)
    }
  }

  // 컴포넌트가 처음 화면에 렌더링될 때(Mount) 단 한 번 상품 목록을 불러옴
  useEffect(() => {
    fetchProducts()
  }, [])

  // 입력 폼의 내용(상품명, 가격)과 수정 모드 아이디를 초기 상태로 되돌리는 함수
  const resetForm = () => {
    setName("")
    setPrice("")
    setEditingId(null)
  }

  // 폼이 제출될 때(상품 등록 또는 수정 버튼 클릭 시) 실행되는 함수
  const handleSubmit = async (e) => {
    // 폼 제출 시 페이지가 새로고침되는 기본 동작 방지
    e.preventDefault()
    if (!name.trim() || price === "") {
      alert("상품명과 가격을 입력해주세요")
      return
    }

    try {
      // 에러 메세지 초기화
      setError("")
      // 현재 editingId가 null이 아니면 수정 모드(true), null이면 등록 모드(false)로 판단
      const isEditing = editingId !== null
      // 수정 모드일 경우 해당 상품 ID가 포함된 주소로, 등록 모드일 경우 기본 API 주소로 요청 URL 설정
      const url = isEditing ? `${API_URL}/${editingId}` : API_URL
      // 수정 모드일 경우 "PUT", 등록 모드일 경우 "POST" 메서드 설정
      const method = isEditing ? "PUT" : "POST"

      // fetch를 이용해 백엔드 서버로 HTTP 요청 전송 (등록 또는 수정)
      const response = await fetch(url, {
        method, // 요청 방식 지정(POST 또는 PUT)
        headers: {
          // 서버로 보내는 데이터가 JSON 형식임
          "Content-Type": "application/json"
        },
        // 서버와 통신할 때는 문자열 형태로만 보낼 수 있어 JSON.stringify 사용
        body: JSON.stringify({
          name: name.trim(),
          // 입력된 가격 값을 숫자로 변환하여 전송
          price: Number(price)
        })
      })

      // 서버가 보낸 응답 데이터를 JSON 객체로 파싱하여 대입
      const data = await response.json()
      // .ok : fetch를 사용할 때 서버로부터 받은 응답이 정상 처리되었는지를 알려주는 t/f 속성
      if (!response.ok) {
        throw new Error(data.message || "요청 처리에 실패했습니다")
      }

      // 등록 또는 수정 작업이 성공하면 폼 상태를 초기화하고
      resetForm()
      // 최신 상품 목록을 다시 불러와 화면을 업데이트
      await fetchProducts()
    } catch (error) {
      console.error(error)
      setError(error.message)
    }
  }

  // 특정 상품의 수정 버튼을 눌렀을 때 
  // 해당 상품의 정보를 입력 폼에 채우고 수정 모드로 전환하는 함수
  const handleEdit = (product) => {
    setName(product.name)
    setPrice(product.price)
    setEditingId(product._id)
  }

  // 특정 상품의 삭제 버튼을 눌렀을 때 실행되는 비동기 함수
  const handleDelete = async (id) => {
    // 사용자에게 삭제 여부를 재확인하는 브라우저 기본 확인창 띄우기
    // window.confirm : 브라우저에서 기본적으로 제공하는 내장 함수
    // 확인/취소 선택 창(팝업)을 띄워줌
    const isconfirmed = window.confirm("상품을 삭제하시겠습니까?")
    // 사용자가 취소를 누르면 삭제 작업을 중단하고 함수 종료
    if (!isconfirmed) {
      return
    }
    try {
      setError("")
      // DELETE 메서드로 백엔드 서버에 해당 상품 삭제 요청 전송
      // 라우터에서 삭제 요청을 받을 때 /:id로 받았기 때문에 주소/id로 들어감
      const response = await fetch(`${API_URL}/${id}`, {
        method: "DELETE"
      })
      const data = await response.json()
      // 삭제 요청이 실패했다면 에러 발생
      if (!response.ok) {
        throw new Error(data.message || "상품 삭제에 실패했습니다")
      }
      // 만약 현재 수정 중이던 상품을 삭제한 경우 폼을 초기화 상태로 되돌림
      if (editingId === id) {
        resetForm()
      }
      // 삭제 완료 후 최신 상품 목록을 다시 불러와 화면 갱신
      await fetchProducts()
    } catch (error) {
      console.error(error)
      setError(error.message)
    }
  }

  return (
    <main className="container">
      <h1>상품 관리</h1>
      <form className="product-form" onSubmit={handleSubmit}>
        <div>
          <label htmlFor="name">상품명</label>
          {/* 상품명 입력 필드 (값이 undefined일 경우 빈 문자열로 안전하게 방어) */}
          <input id="name" type="text" placeholder="상품명을 입력하세요" value={name || ""} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label htmlFor="price">가격</label>
          {/* 가격 입력 필드 (undefined 방어 및 숫자 타입 바인딩) */}
          <input id="price" type="number" min="0" placeholder="가격을 입력하세요" value={price !== undefined ? price : ""}
            onChange={(e) => setPrice(e.target.value)} />
        </div>
        <div className="button-group">
          {/* 현재 수정 중인지(editingId)에 따라 버튼 문구를 "수정 완료" 또는 "상품 등록"으로 동적 변경 */}
          <button type="submit">
            {editingId ? "수정 완료" : "상품 등록"}
          </button>

          {/* 수정 중일 때만 화면에 나타나는 "수정 취소" 버튼 (클릭 시 resetForm 실행) */}
          {editingId && (
            <button type="button" className="cancel-button" onClick={resetForm}>
              수정 취소
            </button>
          )}
        </div>
      </form>

      {error && <p className="error-message">{error}</p>}
      {/* 조건부 렌더링: 로딩 중 -> 데이터 없음 -> 상품 목록 순서로 화면 표시 */}
      {loading ? (
        <p>상품 목록을 불러오는 중입니다</p>
      ) : products.length === 0 ? (
        <p>등록된 상품이 없습니다</p>
      ) : (
        <ul className="product-list">
          {products.map((product) => (
            // 각 상품의 고유 ID(_id)를 key값으로 지정하여 리스트 항목 생성
            <li key={product._id}>
              <div><strong>{product.name}</strong><span>{product.price.toLocaleString()}원</span></div>
              <div className="button-group">
                <button type="button" onClick={() => handleEdit(product)}>수정</button>
                <button type="button" onClick={() => handleDelete(product._id)}>삭제</button>
              </div>
            </li>
          ))}

        </ul>
      )}

    </main>
  )
}