/*
서브쿼리(sub Query)

sql문 안에 들어가는 또 다른 sql(select) 문
select . . . from where 컬럼이름 = (select . . . );
ex) 김사과보다 포인트가 많은 회원을 검색하기
      - 이전까지 배운 것 활용 : select point from member where name='김사과';
         select * from member where point > 150;
       - 서브쿼리 사용 : select * from member where point > (select point from member where name = '김사과');
       
1 - 1 . 단일 행 서브쿼리
결과가 하나의 값만 나오는 서브쿼리
ex) 포인트가 가장 높은 회원 검색하기
=> select * from member where point = ( select max(point) from member);


1 - 2 . 다중 행 서브쿼리
조건을 줘서 결과가 여러 개 나오게 하는 쿼리
연산자 in, any, all 사용
ex) 포인트가 150 이상인  userid 목록에 포함된 회원 검색하기
=> select * from member where userid in (select userid from member where point >= 150);


1 - 3 . from 절 서브쿼리
서브쿼리 결과를 임시 테이블처럼 사용하는 방식
ex) 포인트가 150 이상인  멤버의 이름과 포인트를 조회해 임시 테이블 만들기
=> select name, point from (select name, point from member where point >= 150) as high_point_member;


1 - 4 . select 절 서브쿼리
조회 결과에 서브쿼리 결과를 함께 보여주는 방식
ex) 각 회원의 포인트와 전체 평균 포인트를 함께 검색하기
=> select name, point, (selct avg(point) from member) as avg_point from member;


1 - 5 . exists 서브쿼리
존재 여부를 확인할 때 사용
ex) 주문 내역이 있는 회원을 검색
=> select * from member m where exists (select 1 from orders o where o.member_idx = m.idx);

*/

use ai;

create table orders (
    order_id int auto_increment primary key,
    member_idx int not null,
    product_name varchar(100) not null,
    price int not null,
    order_date datetime default now(),
    foreign key (member_idx) references member(idx)
);

insert into orders(member_idx, product_name, price)
values
(1, '키보드', 50000),
(1, '마우스', 30000),
(2, '모니터', 250000),
(2, '노트북 거치대', 40000),
(3, 'USB', 15000),
(4, '노트북', 1200000),
(4, '헤드셋', 90000);

select * from orders;

-- 1. 주문한 적이 있는 회원들만 조회
select * from member where idx in (select member_idx from orders);

-- 2. 주문한 적이 없는 회원들만 조회
select * from member where idx not in (select member_idx from orders);

-- 3. 가장 비싼 상품을 주문한 회원 조회
select * from member where idx = (select member_idx from orders where price = (select max(price) from orders));









create table voca_new (
	eng varchar(50) primary key,
    kor varchar(50) not null,
    lev int default 1,
    regdate datetime default now()
);

insert into voca_new values('pineapple', '파인애플', 2, now());
insert into voca_new values('papaya', '파파야', 2, now());
insert into voca_new values('blueberry', '블루베리', 1, now());

select * from voca_new;

select eng, kor, lev from voca union select eng, kor, lev from voca_new;
insert into voca_new values('apple', '사과', 1, now());
select eng, kor, lev, regdate from voca union select eng, kor, lev, regdate from voca_new;
select eng, kor, lev from voca union all select eng, kor, lev from voca_new;