/*
	DML(Data Manipulation Language), 데이터 조작어
    select : 데이터 조회(검색)
    insert : 데이터를 테이블에 삽입
    update : 데이터를 수정
    delete : 데이터를 삭제

문자열 사용 시 '' - 작은 따옴표 사용
*/

-- 테이블 생성
create table voca (
	eng varchar(50) primary key,
    kor varchar(50) not null,
    lev int default 1,
    regdate datetime default now()
);
use ai;
desc voca;

-- 데이터 삽입

-- 컬럼에 데이터를 넣어야 함(컬럼 선택 X)
insert into voca values ('apple', '사과', 1, now());
insert into voca (eng, kor) values ('melon', '메론');
insert into voca (eng, kor, lev) values ('avocado', '아보카도', 2);
select * from voca;

-- 모든 데이터를 넣지 않아도 됨( 컬럼을 선택 한 후 values)
insert into voca (eng, kor) values ('banana', '바나나');

-- default 설정한 곳에 null 삽입 시 디폴트값이 아닌  null 삽입됨
insert into voca values ('orange', '오렌지', null, null);
-- 중복 데이터 들어갈 시 -> 에러코드 뜸
-- Error Code: 1062. Duplicate entry 'orange' for key 'voca.PRIMARY'
insert into voca values ('orange', '오렌지', null, null);

-- 데이터 전체 삭제
delete from voca;

-- 데이터 선택 삭제(where 뒤에 특정 프라이머리 키로 잡혀있거나 인덱싱으로 잡혀있는 것등 넣어주는 게 좋음, where절 뒤에 이콜 =은 같다는 의미)
delete from voca where eng = 'banana';


-- 데이터 수정
update voca set lev=1;
update voca set lev=2 where eng='avocado';
update voca set lev=2 where eng='2';
update voca set eng='melon' where kor ='메로나';

select * from voca;


-- 스키마 확인
desc member;
alter table member add gender varchar(10) not null;
select * from member;


-- 회원가입
-- 자동 증가하는 idx가 있기 때문에 전체의 값을 넣는 values() 사용 불가
insert into member (userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3, gender) 
values('apple', '1111', '김사과', '010-1111-1111', 'apple@apple.com', '001011', '4011111', '12345', '서울 서초구', '양재동', '111-11', '여자');
insert into member (userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3, gender)
 values('banana', '2222', '반하나', '010-2222-2222', 'banana@banana.com', '001011', '4011111', '12345', '서울 서초구', '양재동', '111-11', '여자');
insert into member (userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3, gender) 
values('orange', '3333', '오렌지', '010-3333-3333', 'orange@orange.com', '001011', '4011111', '12345', '서울 서초구', '양재동', '111-11', '남자');
insert into member (userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3, gender) 
values('melon', '4444', '이메론', '010-4444-4444', 'melon@melon.com', '001011', '4011111', '12345', '서울 서초구', '양재동', '111-11', '남자');
insert into member (userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3, gender) 
values('cherry', '5555', '채리', '010-5555-5555', 'cherry@cherry.com', '001011', '4011111', '12345', '서울 서초구', '양재동', '111-11', '여자');

-- pk = idx, uni = userid
-- MySQL => pk = 테이블 당 하나 

-- 특정 사람을 뽑아서 그 사람에게 포인트 추가로 주기(pk 기준)
update member set point = 0 where idx = 5;
-- 어떤 사람의 포인트를 0으로 바꾸기(pk 기준)
update member set point = point + 50;
-- 특정 사람을 뽑아서 그 사람에게 포인트 추가로 주기(pk 기준)
update member set point = point + 100 where idx = 2; 
-- update member set point = point + 100 where userid = 'banana'; -- 가능하지만 pk 기준으로 사용하는 편이 더 좋음


-- 검색, 조회
-- 모든 컬럼에 대한 데이터 조회(실무에서 사용 시 데이터 조회하는데 시간이 걸릴 수 있음 -> 원하는 컬럼만 가져오는게 더 나음)
select * from member;
-- 원하는 컬럼에 대한 데이터 조회
select userid from member;
select userid, name from member;
select hp, userid, name from member;

-- as 00 => 컬럼명을 00으로 설정, 띄어쓰기 시 ' ' 로 감싸기
select 100;
select 100 + 50;
select 100 + 50 as 덧셈;
select 100 + 50 as '덧셈 연산';
select ''; -- 빈 문자열
select null; -- 데이터가 안 들어갔다는 뜻
select 100 + ''; -- ''빈 문자열로 확인돼 연산이 됨
select 100 + null; -- null과의 연산의 값은 무조건 null

/*
-- MySQL 연산자

산술 연산자 : +, -, *, /, mod, div
비교 연산자 : =, <, >, <=, >=, <>(다르다)
대입 연산자 : =
논리 연산자 : and, or, not, xor
is : 양쪽의 피연산자가 모두 같으면 True, 아니면 False
between A and B : A 보다는 크거나 같고 B 보다는 작거나 같으면 true 아니면 false
in : 매개변수로 전달된 리스트에 값이 존재하면 true 아니면 false
like : 패턴으로 문자열을 검색하여 값이 존재하면 true 아니면 false

*/


 -- 포인트가 150 이상인 멤버의 아이디, 이름, 포인트 검색
 select userid, name, point from member where point >= 150;

-- 포인트가 150 이상 200 이하인 멤버의 아이디 이름 포인트 성별 검색
select userid, name, point, gender from member where point >= 150 and point <= 200;
select userid, name, point, gender from member where point between 150 and 200;
-- 1, 2 쿼리 내용, 결과 동일 

-- 로그인 예제
select userid from member where userid='apple' and userpw='1111'; -- 성공
select userid from member where userid='apple' and userpw='1112' ;-- 실패

-- 이름이 김사과 반하나 오렌지인 사람의 모든 정보 검색
select * from member where name = '김사과' or name = '반하나' or name ='오렌지';
select * from member where name in ('김사과', '반하나', '오렌지');
-- 1, 2 쿼리 내용, 결과 동일 

-- 새로 추가
insert into member (userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3, regdate, gender)
 values('berry', '6666', '배애리', '010-6666-6666', 'berry@berry.com', '001011', '4011111', '12345', '서울 서초구', '양재동', '111-11', null, '여자');
-- null이 들어간 멤버 찾기
select * from member where regdate is null;
-- null이 안 들어간 멤버 찾기
select * from member where regdate is not null;

-- 아이디가 a로 시작하는 멤버의 정보를 검색(like '0%')
select * from member where userid like 'a%';
-- 아이디가 a로 끝나는 멤버의 정보 검색(like '%0')
select * from member where userid like '%a';
-- 아이디가 a를 포함하는 멤버의 정보 검색(like '%0%')
select * from member where userid like '%a%';
-- 이메일이 .com으로 끝나는 멤버의 정보 검색
select * from member where email like '%.com';
-- 이름이 3자인 멤버 검색(언더스코어 3개)
select * from member where name like '___';
-- 이름이 첫 글자가 김씨인 멤버 검색
select * from member where name like '김__';

-- idx로 오름차순 정렬
select * from member order by idx;
-- idx로 내림차순 정렬
select * from member order by idx desc;
-- 멤버를 포인트 순으로 내림차순 정렬(포인트가 동일할 시 포인트 -> idx 순서)
select * from member order by point desc;
-- 멤버를 포인트 순으로 내림차순 정렬을 한 뒤 포인트가 같으면 최신 가입순으로 정렬
select * from member order by point desc, regdate desc;

-- limit : 일부 로우(레코드)를 검색
-- limit 검색할 로우 개수, limit 시작로우(인덱스) 가져올 로우의 개수
select * from member limit 2; -- 앞에서부터 2개
select * from member limit 2, 3; -- 2번 인덱스부터 3개

-- 멤버에서 포인트순으로 내림차순 정렬 후 포인트가 같다면 가입순으로 내림차순 한 뒤 top 3 검색
select * from member order by point desc, regdate desc limit 3;

/*
group
select 그룹을 맺을 컬럼 또는 집계함수 from 테이블 group by 그룹을 맺을 컬럼
select 그룹을 맺을 컬럼 또는 집계함수 from 테이블 group by 그룹을 맺을 컬럼 having 그룹에 관한 조건
- select 뒤에 일반 컬럼은 넣기 힘듦
*/

-- 성별로 그룹 맺기 (그룹을 맺을 컬럼 - gender)
select gender from member group by gender;

-- 집계함수 사용
select gender, count(idx) as 인원수 from member group by gender;

-- having 사용
select gender, count(idx) as 인원수 from member group by gender having gender='여자';
select gender, count(idx) as 인원수 from member where gender='여자' group by gender;
-- 1, 2 결과는 동일하나 데이터를 꺼내는 순서가 다름

-- 성별로 그룹을 맺고 인원수가 세명 이상인 성별 검색
select gender, count(idx) from member group by gender having count(idx) >= 3;
select gender, count(idx) as 인원수 from member group by gender having 인원수 >= 3;
-- 1, 2 동일 => 별칭 여부 차이

-- 멤버 중 포인트가 50 이상인 멤버 중에서 성별로 그룹을 나눈 뒤 각 그룹의 포인트 평균을 구하고 평균의 포인트가 100 이상인 성별 출력
-- 단 성별이 남자 여자 모두 출력된다면 포인트가 높은 성별을 우선으로 출력
select gender, avg(point) as 평균 from member where point >= 50 group by gender having 평균 >= 100 order by 평균 desc;


