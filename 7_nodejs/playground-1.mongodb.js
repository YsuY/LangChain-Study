// 데이터베이스 선택 및 생성
use("AIdb")

//데이터베이스 insert
//insertOne : 문서를 1개 넣는 메서드, 자바스크립트 객체처럼 넣음
//db : AIdb
//students : 컬렉션(테이블 같은 의미), 컬렉션이 없으면 생성하면서 삽입
use("AIdb") // 얘 까지 같이 드래그 해줘야 AIdb에 들어가고 얘를 드래그하지 않으면 test라는 공간이 따로 생성+삽입 됨
db.students.insertOne({
    userid: "apple",
    name: "김사과", 
    age: 20,
    major: "AI",
    score: 88
}) // 드래그해서 원하는 부분만 실행 가능


//문서 여러개 넣기
use("AIdb")
// insertMany : 여러 문서를 배열로 저장해서 삽입
db.students.insertMany([
    {name: "김사과", age: 20, major: "AI", score: 88},
    {name: "반하나", age: 25, major: "Backend", score: 91},
    {name: "오렌지", age: 30, major: "Frontend", score: 77}
])


// 전체 조회
//find() : 문서를 조회하는 기본 메서드
// {} : 조건이 없다는 뜻
// 실행 원하는 부분 드래그 후 Ctrl + Alt + s : 코드 실행
use("AIdb")
db.students.find({})

/*
  ObjectId
  - 각 문서의 12바이트(24자리 16진수) 고유한 ID로 사용되는 데이터 타입
  - SQL의 기본키와 비슷한 역할을 함
  - 각 문서에 _id 필드를 기본적으로 생성하며 특별히 지정하지 않으면 자동으로 ObjectId 형태로 생성 됨
  

  $eq 같다
  $ne 같지 않다
  $gt 크다
  $gte 크거나 같다
  $lt 작다
  $lte 작거나 같다
*/

// 이름이 김사과인 학생 조회
db.students.find({name:"김사과"})
// 점수가 80점 이상인 학생 조회
db.students.find({score: {$gte:80}}) // gte : 이상
// 나이가 23살 초과인 학생 조회
db.students.find({age: {$gt:23}}) // gt: 초과

// 원하는 필드만 조회
use("AIdb")
db.students.find({}, {name:1, score:1, _id:0}) // 아이디 조회 x, 이름 점수만 조회

// 한 개만 조회
db.students.findOne()

// 점수 정렬
db.students.find({}).sort({score:1}) //점수 오름차순, 1 = 오름차순
db.students.find({}).sort({score:-1}) //점수 내림차순, -1 = 내림차순

//개수 세기
db.students.countDocuments({})

// 특정 조건을 만족하는 학생 수
db.students.countDocuments({score: {$gte: 80}})

// 1개 수정
// 첫 번째 객체 : 누구를 수정할지 조건
// 두 번째 객체 : 무엇을 어떻게 바꿀지 조건
db.students.updateOne(
    {name: "김사과"},
    { $set: {score: 95}}
)

// 여러 데이터 수정
db.students.updateMany(
    {major: "AI"},
    {$set: {major: "Artificial Intelligence"}}
)

//숫자 증가시키기
db.students.updateMany(
    {}, {$inc: {score:3}} //$inc : 증가
)


// 문서 삭제
db.students.deleteOne({name: '오렌지'})

// 여러 문서 삭제
db.students.deleteMany({score:{$lt: 100}})