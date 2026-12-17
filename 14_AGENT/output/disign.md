# 프로젝트 목적

학생의 이름과 점수를 등록하고, 등록된 학생 정보를 이용해 다음 기능을 제공하는 성적 관리 프로그램을 설계한다.

- 학생 성적 등록
- 전체 학생 목록 조회
- 평균 점수 계산
- 최고 점수 학생 조회

프로그램은 `input()`을 사용하지 않는 함수형 API 형태로 설계한다. 따라서 호출자가 함수에 직접 데이터를 전달하고 반환값을 받는다.

- Python 표준 라이브러리만 사용
- 학생 데이터는 변경하지 않는 불변 자료구조로 관리
- 동일한 이름의 학생은 중복 등록하지 않음
- 점수는 `0점 이상 100점 이하`로 제한
- 최고 점수 학생이 여러 명이면 모두 반환

# 필수 기능 목록

1. **성적 관리 객체 생성**
   - 빈 성적 관리 자료구조를 생성한다.

2. **학생 성적 등록**
   - 학생 이름과 점수를 등록한다.
   - 이름은 공백을 제거한 후 저장한다.
   - 점수는 `0~100` 범위만 허용한다.
   - 동일한 이름은 중복 등록하지 않는다.
   - 기존 데이터를 변경하지 않고 새로운 자료구조를 반환한다.

3. **전체 학생 목록 조회**
   - 등록된 모든 학생을 등록 순서대로 반환한다.
   - 등록된 학생이 없으면 빈 튜플을 반환한다.

4. **평균 점수 계산**
   - 전체 학생의 평균 점수를 계산한다.
   - 등록된 학생이 없으면 예외를 발생시킨다.

5. **최고 점수 학생 조회**
   - 가장 높은 점수를 받은 학생을 모두 반환한다.
   - 공동 최고 점수가 있으면 공동 최고 학생을 전부 반환한다.
   - 등록된 학생이 없으면 예외를 발생시킨다.

6. **기능 실행 API**
   - 문자열 기반의 기능 이름으로 기능을 실행할 수 있다.
   - 지원하지 않는 기능 이름은 예외 처리한다.
   - 사용자 입력을 직접 받지 않는다.

# 자료구조

## `Student`

학생 한 명의 정보를 저장하는 불변 데이터 클래스이다.

```python
@dataclass(frozen=True)
class Student:
    name: str
    score: float
```

## `GradeBook`

등록된 학생들을 저장하는 불변 튜플이다.

```python
GradeBook = tuple[Student, ...]
```

튜플을 사용하므로 학생 등록 시 기존 자료를 직접 수정하지 않고 새로운 튜플을 생성한다.

예시:

```python
(
    Student(name="홍길동", score=90.0),
    Student(name="김영희", score=95.0),
)
```

## 기능 이름

```python
"register"   # 학생 등록
"list"       # 전체 목록 조회
"average"    # 평균 점수 계산
"top"        # 최고 점수 학생 조회
```

# 함수 목록과 함수별 역할

## 1. 사용자 정의 예외

```python
class GradeBookError(Exception):
    """성적 관리 프로그램의 기본 예외."""
```

모든 성적 관리 관련 예외의 기본 클래스이다.

```python
class EmptyGradeBookError(GradeBookError):
    """등록된 학생이 없을 때 발생하는 예외."""
```

평균 점수나 최고 점수 조회 시 학생이 없으면 발생한다.

```python
class UnsupportedActionError(GradeBookError):
    """지원하지 않는 기능을 요청했을 때 발생하는 예외."""
```

지원하지 않는 기능 이름을 전달했을 때 발생한다.

## 2. 성적 관리 객체 생성

```python
def create_grade_book() -> GradeBook:
    """빈 성적 관리 자료구조를 생성한다."""
```

반환값:

```python
()
```

## 3. 학생 성적 등록

```python
def register_student(
    grade_book: GradeBook,
    name: str,
    score: int | float,
) -> GradeBook:
    """학생 이름과 점수를 검증한 뒤 새로운 성적 관리 자료구조를 반환한다."""
```

처리 규칙:

- 이름 앞뒤 공백을 제거한다.
- 이름이 비어 있으면 `ValueError`를 발생시킨다.
- 점수가 숫자가 아니면 `TypeError`를 발생시킨다.
- `bool`은 숫자로 취급하지 않는다.
- 점수가 `0~100` 범위를 벗어나면 `ValueError`를 발생시킨다.
- 동일한 이름이 이미 있으면 `ValueError`를 발생시킨다.
- 기존 `grade_book`은 변경하지 않는다.

## 4. 전체 학생 목록 조회

```python
def list_students(grade_book: GradeBook) -> tuple[Student, ...]:
    """등록된 전체 학생 목록을 등록 순서대로 반환한다."""
```

등록된 학생이 없으면 빈 튜플을 반환한다.

## 5. 평균 점수 계산

```python
def calculate_average(grade_book: GradeBook) -> float:
    """전체 학생의 평균 점수를 반환한다."""
```

등록된 학생이 없으면 `EmptyGradeBookError`를 발생시킨다.

## 6. 최고 점수 학생 조회

```python
def find_top_students(grade_book: GradeBook) -> tuple[Student, ...]:
    """최고 점수를 받은 학생을 모두 반환한다."""
```

최고 점수가 동일한 학생이 여러 명이면 모두 반환한다.

등록된 학생이 없으면 `EmptyGradeBookError`를 발생시킨다.

## 7. 기능 실행

```python
def execute_action(
    action: str,
    grade_book: GradeBook,
    *,
    name: str | None = None,
    score: int | float | None = None,
) -> GradeBook | tuple[Student, ...] | float:
    """기능 이름에 따라 성적 관리 기능을 실행한다."""
```

동작:

- `"register"`: `name`, `score`를 이용해 새 `GradeBook` 반환
- `"list"`: 전체 학생 목록 반환
- `"average"`: 평균 점수 반환
- `"top"`: 최고 점수 학생 목록 반환
- 그 외의 값: `UnsupportedActionError` 발생

# 프로그램 흐름

1. `create_grade_book()`을 호출하여 빈 성적 관리 자료구조를 생성한다.
2. `register_student()`에 학생 이름과 점수를 전달한다.
3. 반환된 새로운 `GradeBook`을 다음 호출에 사용한다.
4. `list_students()`로 전체 학생 목록을 조회한다.
5. `calculate_average()`로 평균 점수를 계산한다.
6. `find_top_students()`로 최고 점수 학생을 조회한다.
7. 등록되지 않은 학생이 있거나 잘못된 값이 입력되면 정의된 예외를 처리한다.

예시 흐름:

```python
grade_book = create_grade_book()

grade_book = register_student(grade_book, "홍길동", 90)
grade_book = register_student(grade_book, "김영희", 95)
grade_book = register_student(grade_book, "이철수", 95)

students = list_students(grade_book)
average = calculate_average(grade_book)
top_students = find_top_students(grade_book)
```

# 예외 처리 요구사항

- 이름이 문자열이 아니면 `TypeError`를 발생시킨다.
- 이름이 비어 있거나 공백만 있으면 `ValueError`를 발생시킨다.
- 점수가 `int` 또는 `float`가 아니면 `TypeError`를 발생시킨다.
- `True`, `False`는 점수로 허용하지 않는다.
- 점수가 `0보다 작거나 100보다 크면` `ValueError`를 발생시킨다.
- 동일한 이름을 등록하면 `ValueError`를 발생시킨다.
- 등록된 학생이 없는 상태에서 평균 점수를 요청하면 `EmptyGradeBookError`를 발생시킨다.
- 등록된 학생이 없는 상태에서 최고 점수 학생을 요청하면 `EmptyGradeBookError`를 발생시킨다.
- 지원하지 않는 기능 이름을 전달하면 `UnsupportedActionError`를 발생시킨다.
- 예외 메시지는 호출자가 문제를 쉽게 파악할 수 있도록 작성한다.

# 전체 구현 코드

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True)
class Student:
    """학생 한 명의 이름과 점수를 저장한다."""

    name: str
    score: float


GradeBook: TypeAlias = tuple[Student, ...]


class GradeBookError(Exception):
    """성적 관리 프로그램의 기본 예외."""


class EmptyGradeBookError(GradeBookError):
    """등록된 학생이 없을 때 발생하는 예외."""


class UnsupportedActionError(GradeBookError):
    """지원하지 않는 기능을 요청했을 때 발생하는 예외."""


def create_grade_book() -> GradeBook:
    """빈 성적 관리 자료구조를 생성한다."""
    return ()


def register_student(
    grade_book: GradeBook,
    name: str,
    score: int | float,
) -> GradeBook:
    """
    학생을 등록한 새로운 GradeBook을 반환한다.

    기존 grade_book은 변경하지 않는다.
    """
    if not isinstance(name, str):
        raise TypeError("학생 이름은 문자열이어야 합니다.")

    normalized_name = name.strip()

    if not normalized_name:
        raise ValueError("학생 이름은 비어 있을 수 없습니다.")

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise TypeError("점수는 숫자여야 합니다.")

    numeric_score = float(score)

    if not 0 <= numeric_score <= 100:
        raise ValueError("점수는 0점 이상 100점 이하이어야 합니다.")

    if any(student.name == normalized_name for student in grade_book):
        raise ValueError(
            f"이미 등록된 학생입니다: {normalized_name}"
        )

    new_student = Student(
        name=normalized_name,
        score=numeric_score,
    )

    return (*grade_book, new_student)


def list_students(grade_book: GradeBook) -> tuple[Student, ...]:
    """등록된 전체 학생 목록을 반환한다."""
    return tuple(grade_book)


def calculate_average(grade_book: GradeBook) -> float:
    """전체 학생의 평균 점수를 반환한다."""
    if not grade_book:
        raise EmptyGradeBookError(
            "등록된 학생이 없어 평균 점수를 계산할 수 없습니다."
        )

    total_score = sum(student.score for student in grade_book)
    return total_score / len(grade_book)


def find_top_students(grade_book: GradeBook) -> tuple[Student, ...]:
    """최고 점수를 받은 학생을 모두 반환한다."""
    if not grade_book:
        raise EmptyGradeBookError(
            "등록된 학생이 없어 최고 점수를 조회할 수 없습니다."
        )

    highest_score = max(student.score for student in grade_book)

    return tuple(
        student
        for student in grade_book
        if student.score == highest_score
    )


def execute_action(
    action: str,
    grade_book: GradeBook,
    *,
    name: str | None = None,
    score: int | float | None = None,
) -> GradeBook | tuple[Student, ...] | float:
    """
    기능 이름에 따라 성적 관리 기능을 실행한다.

    지원 기능:
    - register
    - list
    - average
    - top
    """
    if action == "register":
        if name is None:
            raise ValueError("학생 등록에는 이름이 필요합니다.")

        if score is None:
            raise ValueError("학생 등록에는 점수가 필요합니다.")

        return register_student(grade_book, name, score)

    if action == "list":
        return list_students(grade_book)

    if action == "average":
        return calculate_average(grade_book)

    if action == "top":
        return find_top_students(grade_book)

    raise UnsupportedActionError(
        f"지원하지 않는 기능입니다: {action}"
    )
```

## 사용 예시

```python
grade_book = create_grade_book()

grade_book = register_student(grade_book, " 홍길동 ", 90)
grade_book = register_student(grade_book, "김영희", 95)
grade_book = register_student(grade_book, "이철수", 95)

print(list_students(grade_book))
# (
#     Student(name='홍길동', score=90.0),
#     Student(name='김영희', score=95.0),
#     Student(name='이철수', score=95.0)
# )

print(calculate_average(grade_book))
# 93.33333333333333

print(find_top_students(grade_book))
# (
#     Student(name='김영희', score=95.0),
#     Student(name='이철수', score=95.0),
# )
```

예외 처리 예시:

```python
try:
    grade_book = register_student(grade_book, "", 80)
except ValueError as error:
    print(error)
# 학생 이름은 비어 있을 수 없습니다.
```

이 설계는 콘솔 입력이나 입력 대기 없이 다른 프로그램, 웹 API, 테스트 코드 등에서 직접 호출할 수 있는 함수형 성적 관리 API이다.