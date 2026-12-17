import cv2 
import numpy as np

"""
윤곽선(Contour)
- 객체의 바깥 경계선을 이루는 좌표들의 집합
"""

img = cv2.imread("./images/contours.bmp", cv2.IMREAD_GRAYSCALE)
milkdrop = cv2.imread("./images/milkdrop.bmp", cv2.IMREAD_GRAYSCALE)

# 이미지 이진화
_, img_bin = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
_, milk_bin = cv2.threshold(milkdrop, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)


"""
cv2.findContours(image, mode, method) / (입력 이미지, 찾는 방식, 좌표 저장 방식)
mode : 윤곽선 사이의 부모/자식 관계를 어떻게 가져올지 설정 
    RETR_EXTERNAL : 바깥 윤곽선만 반환 / 겉모양만 중요할 때 사용(객체 개수 세기, 도형 분류 등)
    RETR_CCOMP : 바깥 + 내부 윤곽선 모두 반환(2계층 구조로 반환) / 바깥과 내부, 2단계로 나눠 구분하고 싶을 때 사용
    RETR_LIST : 부모-자식 관계를 중요하게 관리하지 않고 모든 윤곽선을 반환 / 보이는 모든 윤곽선 자체만 필요할 때 사용
    RETR_TREE : 모든 윤곽선을 반환하며 부모-자식 관계까지 전체 구조를 보존 / 중첩 관계 전체가 중요할 때 사용
method : 경계 좌표를 얼마나 자세하게 저장할 것인지 설정(CHAIN_APPROX_SIMPLE, CHAIN_APPROX_NONE)

contours : 모든 윤곽선. 하나의 좌표가 아니라 여러 좌표의 집합. len(contours) => 찾은 윤곽선의 개수
RETR_CCOMP : 바깥 윤곽선과 내부 윤곽선을 모두 반환
CHAIN_APPROX_SIMPLE : 윤곽선 경계의 중간 좌표들을 줄임(ex. 사각형 기준 : 꼭지점의 좌표만 남기고, 그 사이 좌표 생략)
hierarchy : 윤곽선끼리의 관계를 저장. ex) [2, -1, 1, -1] => next(다음 형제), previous(
    이전 형제/-1은 없다는 뜻), first_chile(첫 번째 자식 윤곽선), parent(부모 윤곽선/ -1은 없다는 뜻)
"""


# 이진화된 이미지에서 객체의 윤곽선을 찾고, 윤곽선 간의 계층 구조도 함께 반환
contours, hierarchy = cv2.findContours(img_bin, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
milk_contours, milk_hierarchy = cv2.findContours(milk_bin, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

print("contours 개수: ", len(contours))
print("milk_contours 개수: ", len(milk_contours))

print("hierarchy: ")
print(hierarchy)

dst = cv2.cvtColor(img_bin, cv2.COLOR_GRAY2BGR)

# 전체 윤곽선 그리기
# (이미지, 윤곽선들, 몇 번째 윤곽선, 색상, 두께)
# -1 : 모든 윤곽선 그리기
cv2.drawContours(dst, contours, -1, (0, 0, 255), 2)

# 너비 높이 가져오기
# milk_bin은 그레이스케일이기 때문에 [:2] 생략 가능
h, w = milk_bin.shape[:2]
# 새로운 검은색 이미지 만들기
# 그레이스케일은 (h, w)지만 새 이미지는 컬러 이미지라 (h, w, 3)
dst_milk = np.zeros((h, w, 3), dtype=np.uint8)


# milk_contours의 윤곽선을 하나씩 반복
# i = 윤곽선 번호(0, 1, 2, ...)
# contour = 현재 i번째 윤곽선의 좌표 데이터
for i, contours in enumerate(milk_contours):
    # 윤곽선 번호 i를 이용해서 윤곽선마다 다른 BGR 색상을 생성
    # % 256을 사용해서 각 색상값이 0~255 범위를 벗어나지 않도록 함
    color = ((37 * i) % 256, (97 * i) % 256, (173 * i) % 256)
    # (이미지, 윤곽선들, 몇 번째 윤곽선, 색상, 두께)
    cv2.drawContours(dst_milk, milk_contours, i, color, 2)

cv2.imshow("img_bin", img_bin)
cv2.imshow("dst", dst)
cv2.imshow("milk_bin", milk_bin)
cv2.imshow("dst_milk", dst_milk)
cv2.waitKey(0)
cv2.destroyAllWindows()