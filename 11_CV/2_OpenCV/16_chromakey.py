import cv2
# 프로그램 종료 등의 기능을 사용
import sys

# 크로마키 영상 불러오기
cap_foreground = cv2.VideoCapture("./movies/woman.mp4")
# 배경 영상 불러오기
cap_background = cv2.VideoCapture("./movies/sea.mp4")

# 파일을 만들 때는 FPS 필요
fps = cap_foreground.get(cv2.CAP_PROP_FPS)
# FPS를 이용해 프레임 사이의 재생 시간을 밀리초(ms) 단위로 계산
delay = max(1, round(1000 / fps)) if fps > 0 else 30

print(fps)
print(delay)

# 한 프레임씩 처리
while True:
    # 크로마키 영상에서 프레임 하나 읽기
    ret1, frame1 = cap_foreground.read()
    # 프레임을 제대로 못 읽는다면 종료
    if not ret1:
        break
    # 배경 영상에서 프레임 하나 읽기
    ret2, frame2 = cap_background.read()
    if not ret2:
        # 배경 영상과 크로마키 영상의 길이가 맞지 않기 때문에 배경 영상이 끝나면 재생 위치를 첫 번째 프레임으로 다시 되돌림
        cap_background.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret2, frame2 = cap_background.read()
        if not ret2:
            break
    # 두 영상 크기가 다르면 배경 영상을 전경 영상 크기에 맞춤
    # frame1의 너비와 높이를 frame2에 적용(리사이즈)
    frame2 = cv2.resize(frame2, (frame1.shape[1], frame1.shape[0]))
    
    # 전경 영상을 HSV로 변환
    hsv = cv2.cvtColor(frame1, cv2.COLOR_BGR2HSV)
    # 초록색의 최솟값, 최댓값 설정
    lower_green = (50, 150, 0)
    upper_green = (90, 255, 255)
    
    # HSV 이미지에서 지정한 초록색 범위에 해당하는 부분을 찾아 마스크로 만듦
    green_mask = cv2.inRange(hsv, lower_green, upper_green)
    
    # 크로마키 영상 복사
    result = frame1.copy()
    # green_mask가 흰색(255)인 초록색 부분에 배경 영상(frame2)을 복사
    cv2.copyTo(frame2, green_mask, result)
    
    cv2.imshow("chromakey", result)
    cv2.imshow("mask", green_mask)
    key = cv2.waitKey(delay)
    
    if key == ord(" "):
        cv2.waitKey(0)
    elif key == 27:
        break
    
    
cap_foreground.release()
cap_background.release()
cv2.destroyAllWindows()