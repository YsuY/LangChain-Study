-- 데이터 베이스 확인하기
show databases;

-- 데이터 베이스(이름-ai) 생성하기
create database ai;

/*
SQL은 대소문자를 가리지 않음 

테이블
- 데이터를 행과 열로 스키마에 따라 저장할 수 있는 구조
create table 테이블명(
	컬럼명1 데이터타입 제약조건,
    컬럼명2 데이터타입 제약조건,
    컬럼명3 데이터타입 제약조건,
	. . .)

데이터 타입
- 정수 : int, bigint
- 실수 : float(소수점 6번째), double, decimal(소숫점 자리수를 정할 수 있음)
- 문자형 : char(바이트 고정), varchar(가변형) -> 차이점 정리하기, text, 글자 이외의 타입 -> binary(바이트 고정), varbinary(가변형)
- 날짜형 : date, time, datatime, timestamp

제약조건
- 데이터의 무결성을 지키기 위해 데이터를 입력받을 때 실행되는 검사 규칙
- not null : null값을 허용하지 않음
- unique : 중복값 허용하지 않음, null값은 허용
- default : null 값 삽입 시 기본이 되는 값 설정
- primary key
	1. null값 허용하지 않음
	2. 중복값 허용하지 않음
    3. 인덱싱 설정
    4. 참조키(외래키)와 쌍으로 연결
- foreign key : 기본키와 쌍으로 연결
- auto_increment : 데이터를 직접 삽입하지 못함, 자동 증가되는 숫자 삽입
    
스키마
- 데이터베이스의 구조와 제약조건에 관한 명세를 기술한 집합

DDL(데이터 정의어)
create : 데이터베이스, 테이블, 뷰 등을 생성
alter : 기존 객체(테이블, 뷰 등)의 구조 변경
drop : 객체(테이블, 뷰, 인덱스 등)를 완전히 삭제
truncate : 테이블의 모든 데이터를 삭제하지만, 구조는 남길 때(롤백 불가)
*/

-- 데이터베이스 선택(어디다 만들 것인지)
use ai;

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

-- datetime default now() : 현재 시간으로 자동 설정

-- 테이블 확인하기
desc member;

-- 테이블 삭제하기
drop table member;

-- 테이블 안의 컬럼 삭제하기
alter table member drop point;

-- 컬럼 추가하기
alter table member add point int default 1000;

-- 컬럼 수정하기
alter table member modify column point int default 100;

select * from member;

