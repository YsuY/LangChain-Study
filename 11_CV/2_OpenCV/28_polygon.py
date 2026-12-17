import cv2
import math

# 도형의 윤곽선을 감싸는 사각형을 그리는 함수
def set_label(image, contour, label):
    x, y, w, h = cv2.boundingRect(contour)
    pt1 = (x, y)
    pt2 = (x + w, y + h)
    cv2.rectangle(image, pt1, pt2, (0, 0, 255), 2)
    
    # 도형 위쪽(y - 5)에 글씨 표시/ 글씨가 이미지 위쪽을 벗어나지 않도록 y 좌표를 최소 20으로 제한
    text_y = max(y - 5, 20)
    # 이미지에 도형 이름(label)을 출력
    # (x, text_y) : 글씨가 시작될 위치
    cv2.putText(image, label, (x, text_y), cv2.FONT_HERSHEY_COMPLEX, 0.7, (0, 0, 255), 1)


# 그레이스케일/컬러로 이미지를 가져오는 건 뭘 할건지에 따라 달라질 수 있음
img = cv2.imread("./images/polygon.bmp")

# 그레이스케일로 변환 => 그레이스케일을 Otsu 이진화하면 색마다 밝기가 달라서 일부 도형이 이상하게 분리될 수 있음
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 이진화
# cv2.THRESH_BINARY : 임계값을 기준으로 임계값보다 높으면 흰색. 낮으면 검정색
# cv2.THRESH_BINARY_INV : 기존 바이너리를 뒤집음 => 높으면 검정색, 낮으면 흰색
_, img_bin = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)

# 윤곽선 찾기
# RETR_EXTERNAL : 바깥 외곽선만 반환
# 도형 분류를 위해 윤곽선만 가져오고 계층 간의 관계는 사용하지 않으므로 contour, _ 로 받기
contours, _ = cv2.findContours(img_bin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# 외곽선의 갯수만큼 for문 돌리기
for contour in contours:
    # 면적 찾기
    area = cv2.contourArea(contour)
    
    # 노이즈 제거
    if area < 50:
        continue
    
    # 도형 1개의 둘레 구하기
    # arcLength() : 둘레를 계산하는 함수 / True : 시작점과 끝점 좌표를 이어 폐곡선을 만듦(False일 경우 도형 모양이 안 됨)
    perimeter = cv2.arcLength(contour, True)
    print(perimeter)

    # 원본 윤곽선과 근사 윤곽선 사이의 최대 허용 거리
    # 계산 후 값이 작으면 꼭짓점이 많이 남고, 크면 꼭짓점이 적게 남음
    epsilon = 0.02 * perimeter    
    
    """
    approxPolyDP()
    - 복잡한 윤곽선을 더 적은 수의 꼭짓점으로 근사
    """
    
    # epsilon을 사용해 윤곽선 단순화 -> 남은 꼭짓점 개수 세기
    approx = cv2.approxPolyDP(contour, epsilon, True)
    vertext_count = len(approx)
    print("꼭짓점 수 : ", vertext_count)
    
    if vertext_count == 3:
        set_label(img, contour, "TRIANGLE")
    elif vertext_count == 4:
        set_label(img, contour, "QUAD")
    else:
        if perimeter == 0:
            continue
        # 원형도 게산(얼마나 원에 가까운지 숫자로 계산)
        circularity = (4.0 * math.pi * area / (perimeter * perimeter))
        print("원형도 : ", circularity)
        
        if circularity > 0.8:
            set_label(img, contour, "CIRCLE")
        else:
            set_label(img, contour, "OTHER")


    
    
  

# cv2.imshow("img", img)
# cv2.imshow("gray", gray)
cv2.imshow("binary", img_bin)
cv2.imshow("polygon result", img)

cv2.waitKey(0)
cv2.destroyAllWindows()