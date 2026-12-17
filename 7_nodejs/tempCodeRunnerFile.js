use("AIdb")
// insertMany : 여러 문서를 배열로 저장해서 삽입
db.students.insertMany([
    {name: "김사과", age: 20, major: "AI", score: 88}
    {name: "반하나", age: 25, major: "Backend", score: 91}
    {name: "오렌지", age: 30, major: "Frontend", score: 77}
])