/*
 
 사용자 계정
 - 데이터 베이스에 접속할 수 있는 로그인 계정
 - root 계정은 모든 권한을 가진 계정이기 때문에 실제 사용시 위험할 수 있음
- 프로젝트별로 계정을 따로 만들고 필요한 권한만 부여하는 것이 일반적

*/

-- 사용자 계정 만들기
-- localhost : 사용하고 있는 컴퓨터, 같은(현재 사용하고있는) 컴퓨터에서만 접속, 외부접근 X
-- create user '계정명'@'접속위치' identified by '비밀번호';
-- 'apple'@'%' : 어디서든 접속 가능
-- 'apple'@'192.168.0.%' : 192.168.0으로 시작하는 내부망에서만 접속 가능
-- 'apple'@'192.168.0.10' : 특정 ip에서만 접속 가능

create user 'apple'@'localhost' identified by '1111';


-- grant : 권한 부여 방법
-- grant 권한 종류 on 데이터베이스명.테이블명 to '계정명'@'접속위치'
-- all : 모든 일반 권한 (select, insert, update, delete, create, drop, alter, index)
-- ai.* : ai 데이터베이스 안의 모든 테이블 ('*', ai.member)

grant all on ai.* to 'apple'@'localhost';

-- 어떤 권한을 부여했는지 확인 

show grants for 'apple'@'localhost';


-- 새로운 계정 만들기 -> select 권한만 부여하기
create user 'banana'@'localhost' identified by '2222';
grant select on ai.* to 'banana'@'localhost';


create user 'orange'@'localhost' identified by '3333';
grant select, insert, update, delete on ai.* to 'orange'@'localhost';

-- 권한 회수하기 : revoke
revoke delete on ai.* from 'orange'@'localhost';

-- 사용자 비밀번호 바꾸기 : alter
alter user 'banana'@'localhost' identified by '1004';

-- 사용자 삭제 : drop
drop user 'banana'@'localhost';


-- 실습 과제 : 데이터베이스 생성(testdb), 테이블 생성(member), 사용자 계정 생성(user1, user2), 권한(select,update,insert만) 

-- 데이터베이스 생성
create database testdb;
use testdb;

-- 테이블 생성
create table member (
	idx int auto_increment primary key,
    userid varchar(20) unique not null,
    userpw varchar(20) not null,
    name varchar(20) not null,
    hp varchar(20) not null,
    email varchar(50) not null,
    ssn1 char(6) not null,
    ssn2 char(7) not null,
    zipcode varchar(5),
    address1 varchar(100),
    address2 varchar(100),
    address3 varchar(100),
    regdate datetime default now(),
    point int default 1000
    );
    
-- 사용자 계정 만들기( 22 -> 컴퓨터 연결 / 1111 -> 노트북 연결)
create user 'user22'@'%' identified by '2222';
create user 'user1111'@'192.168.162.%' identified by '1111';

-- 권한 부여
grant select,update,insert on testdb.* to 'user22'@'%';
grant select,update,insert on testdb.* to 'user2'@'192.168.162.%';