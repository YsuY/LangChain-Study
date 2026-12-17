import cv2


"""
연결 요소 라벨링(Connected Componenets Labeling)
- 이진 영상에서 서로 붙어있는 흰색 픽셀 덩어리를 하나의 객체로 보고 번호를 붙이는 작업

"""

img = cv2.imread("./images/keyboard.bmp", cv2.IMREAD_GRAYSCALE)

# 이진화 시키기
# 임계값보다 큰 픽셀은 255(흰색), 작거나 같은 픽셀은 0(검은색)으로 이진화
# 첫 번째 반환값(계산된 임계값)은 사용하지 않으므로 _로 받음 => 임계값은 필요 없고 이미지만 필요한 상태이므로.
# _ : 관례상 값은 받아오지만 그 값을 사용하지 않을 때.
_, img_bin = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)

dst = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

# cv2.connectedComponentsWithStats() : 이진 이미지에서 붙어 있는 흰색 픽셀들을 하나의 덩어리로 묶고, 각 덩어리의 정보까지 구해주는 함수
# 라벨링을 수행하면서 객체에 대한 정보를 계산
# count : 전체 라벨 개수. 배경도 하나의 라벨로 인식
# labels : 원본 영상과 크기가 같은 2차원 배열이며, 각각의 픽셀이 몇 번 객체에 속하는지 저장
# stats : 각 객체의 위치와 크기 정보. 
# centroids : 각 객체의 중심 좌표
# connectivity : 픽셀들이 어떤 방향으로 붙어 있으면 같은 객체로 판단할지를 결정(보통 4, 8)
# connectivity=8 : 상하좌우+대각선 => 해당 8갈래로 붙어있으면 같은 객체로 판단
count, labels, stats, centroids = cv2.connectedComponentsWithStats(img_bin, connectivity=8)

print("라벨 개수(배경 포함) : ", count)
print("라벨 개수(배경 제외) : ", count - 1) # 정확한 개수 측정

print("labels shape : ", labels.shape)
print("labels 일부 : ", labels[:10, :10]) # 배열의 왼쪽 위쪽 10x10 부분만 잘라서 출력

print("stats :")
print(stats) # 출력 시 나오는 첫 번째 결과 : 배경(0 0 512 256750)

print("centroids : ")
print(centroids)



# x좌표, y좌표, 너비, 높이, 픽셀 개수
# 0번은 배경이기 때문에, 1부터 시작
for i in range(1, count):
    x = stats[i, cv2.CC_STAT_LEFT]
    y = stats[i, cv2.CC_STAT_TOP]
    w = stats[i, cv2.CC_STAT_WIDTH]
    h = stats[i, cv2.CC_STAT_HEIGHT]
    area = stats[i, cv2.CC_STAT_AREA]

    # 객체가 너무 작다고 판단되면 노이즈로 판단(제거)
    if area < 30:
        continue
    
    cx, cy = centroids[i]
    
    # 객체를 감싸는 노란색 사각형 그리기
    # (x, y), (x+w, y+h) : 사각형의 왼쪽 위, 오른쪽 아래 좌표
    cv2.rectangle(dst, (x, y), (x+w, y+h), (0, 255, 255), 2)
    # 객체의 중심점에 빨간색 원 그리기
    # (int(cx), int(cy)) : 객체의 중심 좌표를 정수로 변환
    cv2.circle(dst, (int(cx), int(cy)), 3, (0, 0, 255), -1)



cv2.imshow("img", img) # 원본
cv2.imshow("bin", img_bin) # 이진화 된 이미지
cv2.imshow("labeling result", dst) # 객체별 라벨링 결과를 시각적으로 표현한 이미지


cv2.waitKey(0)
cv2.destroyAllWindows()