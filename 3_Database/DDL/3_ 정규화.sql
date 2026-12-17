/*
정규화(Normalization)
- 데이터 베이스 테이블을 효율적으로 구조화하는 작업
- 중복 데이터를 줄이고 데이터가 꼬이지 않게 테이블을 나누는 과정
- 데이터 무결성 유지, 유지보수 편리성 증가

정규화 단계
제1 정규형(1NF) : 원자값이 아닌 도메인 분해, 하나의 칸에는 하나의 값만 들어가야 함
제2 정규형(2NF) : 부분적 함수 종속 제거, 1NF를 만족하고, 기본키 전체에 완전 종속되어야 함
제3 정규형(3NF) : 이행적 함수 종속 제거, 2NF를 만족해야 함 이행적 종송 : A-> B, B -> C, A-> C
BCNF 정규화(BCNF) : 결정자이면서 후보키가 아닌 것 제거
제4 정규형(4NF) : 다치 종속 제거
제5 정규형(5NF) : 조인 종속성 이용

이상 현상
- 수정 이상
- 삭제 이상
- 삽입 이상


*/

-- 비정규화 테이블
create table student(
	student_id int,
	student_name varchar(50),
    course_name varchar(50),
    professor_name varchar(50),
    professor_phone varchar(50)
);
    
-- student -- 학생 테이블
create table student(
	student_id int primary key,
    student_name varchar(20)
    );

-- professor --교수 테이블
create table professor(
	professor_id int primary key,
    professor_name varchar(20),
    professor_phone varchar(20)
);

-- course --과목 테이블
create table course(
	course_id int primary key,
    course_name varchar(50),
    professor_id int,
    foreign key (professor_id) references professor(professor_id)
);


-- enroll -- 수강 테이블
create table enroll(
	student_id int,
    course_id int,
    foreign key (student_id) references student(student_id),
    foreign key (course_id) references course(course_id),
    primary key(student_id)
);


-- 

--

--

select * from member;

-- 프로필 테이블 생성
create table profile(
	idx int not null,
    height double,
    weight double,
    mbti varchar(10),
    foreign key (idx) references member(idx)
);

-- 프로필에 데이터 넣기
select * from profile;
insert into profile values(1, 160, 50, 'ISTJ');
insert into profile values(3, 170, 70, 'ESTJ');
insert into profile values(4, 175, 80, 'ENFJ');
insert into profile values(6, 175, 80, 'ENFJ');
-- insert into profile values(7, 175, 80, 'ISTJ'); -- 외래키 제약조건 위배( id 7번은 존재하지 않음)

-- 멤버 테이블(아이디 이름 성별)과 프로필 테이블(엠비티아이)를 한 번에 다 출력하려면 join 사용 -> inner join(교집합)
-- idx, userid, name, gender, mbti
select member.idx, userid, name, gender, mbti from member inner join profile on member.idx = profile.idx;
select m.idx, m.userid, m.name, m.gender, p.mbti from member as m inner join profile as p on m.idx = p.idx;
-- 1, 2번 코드 결과 과정 동일 => 별칭 여부의 차이

-- left join 사용 시 -> 멤버 테이블에 있는 내용 전부 출력 -> 왼쪽 테이블(멤버 테이블)을 기준으로 하기 때문
select m.idx, m.userid, m.name, m.gender, p.mbti from member as m left join profile as p on m.idx = p.idx;

-- right join 사용 시 -> inner join과 동일한 결과
select m.idx, m.userid, m.name, m.gender, p.mbti from member as m right join profile as p on m.idx = p.idx;


-- cross join 사용 예시 -> 위 코드와 다른 내용들 삽입-> userid 하나 당 다른 모든 내용 연결 **
select userid, name, gender, mbti from member cross join profile;
















