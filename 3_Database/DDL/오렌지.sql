use ai;
select * from member;
insert into member(userid, userpw, name, hp, email, ssn1, ssn2, zipcode, address1, address2, address3) values('avocado', '7777', '안가도', 'avocado@avocado.com','001011', '4011111', '12345', '서울 서초구', '양재동');
delete from member where idx = 7;

delete from member where idx = 8;