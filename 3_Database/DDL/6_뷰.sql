/*
	뷰(view)
    - select문을 저장해둔 가상의 테이블
    - create view 뷰이름 as select문
    - 뷰를 사용하는 이유
    1 . 복잡한 SQL을 단순화
    2 . 재사용(자주 쓰는 조회 저장)
    3 . 가독성(SQL을 보기 쉽게 구성)
    4 . 보안(특정 컬럼만 공개)
    - 데이터를 직접 저장하지 않음(원본 테이블의 select 결과를 보여주는 가상 테이블)
    -member테이블 데이터를 변경 -> view 결과도 같이 변경됨
*/
use ai;

-- 뷰 만들기
create view vip_member as select userid, name, point from member where point >=100;
select * from vip_member;

-- view는 select처럼 사용 가능
select * from vip_member where point >= 150;

-- 회원 주소 뷰 만들기(뷰 이름 : member_address, select : userid, name, address1 + address2 + address3 as address)
create view member_addresss as select userid, name, concat(address1, ' ', address2, ' ', address3) as address from member;
select * from member_addresss;
select * from member;
create or replace view member_addresss as select userid, name, concat(address1, ' ', address2, ' ', address3) as address from member;

-- 뷰 수정하기 : or replace
create or replace view vip_member as select userid, name, point from member where point >=100;
select * from vip_member;

-- 뷰 삭제하기 : drop
drop view vip_member; 

-- 뷰 구조 확인하기
show create view vip_member;

-- 뷰 목록 확인하기 : VIEW 는 대문자로 적을 것
show full tables where table_type = 'VIEW';

-- 기존 order 테이블 꺼내기
select * from orders;
delete from orders where order_id = 8;
delete from orders where order_id = 9;
delete from orders where order_id = 10;
delete from orders where order_id = 11;
delete from orders where order_id = 12;
delete from orders where order_id = 13;
delete from orders where order_id = 14;

select m.userid, m.name, o.product_name, o.price, o.drder_date from member m join orders o on m.idx = o.member_idx;
-- = 뷰 테이블로 만들기
create view member_order as
select m.userid, m.name, o.product_name, o.price, o.order_date from member m join orders o on m.idx = o.member_idx;
select * from member_order;































