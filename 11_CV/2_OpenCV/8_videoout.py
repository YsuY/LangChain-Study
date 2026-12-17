import cv2
import sys

# 경로 작성 : VideoCapture() 사용
cap1 = cv2.VideoCapture("./movies/232538_tiny.mp4")
cap2 = cv2.VideoCapture("./movies/276624_tiny.mp4")

# 비디오 둘 중 하나라도 열 수 없다면
if not cap1.isOpened() or not cap2.isOpened():
    print('입력 동영상 중 하나 이상을 열 수 없습니다.')
    sys.exit() # 종료
    
# 영상 연결 시 해상도를 맞춰야함(현재 cap1, 2의 해상도는 동일한 상태)

# 가로, 세로, 픽셀 수, 초당 프레임
width = int(cap1.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap1.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps1 = cap1.get(cv2.CAP_PROP_FPS)
fps2 = cap2.get(cv2.CAP_PROP_FPS)

print('너비: ', width) # 640
print('높이: ', height) # 360
print('FPS: ', fps1) # 25.0
print('FPS: ', fps2) # 30.0


# fourcc(Four Character code)
# 4개의 문자(네글자)로 동영상 코덱을 지정하는 코드
"""
이미지(영상) : 1920 * 1080 * 3 byte = 6.2MB
1초에 30fps > 186MB
1분 > 11GB

코텍 / 동영상 포멧

.mp4, avi, mov, mkv .. : 컨테이너. 동영상 파일 포멧(감싸주는 역할만 수행)
H.264, H.265, XVID, MJPG, AVI : 코덱(압축하는 방법, 알고리즘)

movie.mp4
MP4 컨테이너 
Video: H.264
Audio: AAD
자막 / 시간 정보 등...


코덱 종류
XVID, MJPG, H.264(H264), H.265/HEVC, VP9, AV1



"""

# 코덱(어떤 방식으로 압축해서 저장할 것인지) 지정
# () 안에 * 붙이고 사용
# * : 언패킹(unpacking)
# (*"XVID") => 'X', 'V', 'I', 'D'
fourcc = cv2.VideoWriter_fourcc(*"XVID")

# 동영상 파일에 영상을 저장하기 위한 객체를 만들려고 하는 것
# 확장명은 어떤 컨테이너를 사용할 것인지 기재
# (동영상 파일 이름, 코덱, 초당 저장할 프레임 수, (영상 크기))
out = cv2.VideoWriter("mix.avi", fourcc, fps1, (width, height))

if not out.isOpened():
    cap1.release()
    cap2.release()
    raise RuntimeError('출력 동영상 파일을 생성할 수 없습니다.')

# 1초에 25번 돔
delay = max(1, round(1000/fps1))
stop = False

# cap1 >프레임 하나씩 읽기 > 크기가 다르면 width × height로 변경 >out에 저장 >ap1 끝 > cap2 > 프레임 하나씩 읽기 > 크기 맞추기 > out에 저장
for cap in (cap1, cap2):
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        # 0 : 높이, 1 : 너비
        if frame.shape[1] != width or frame.shape[0] != height:
            frame = cv2.resize(frame, (width, height))
        out.write(frame)
        cv2.imshow('output', frame)
        if cv2.waitKey(delay) == 27:
            stop = True
            break
    if stop:
        break
    
cap1.release()
cap2.release()
out.release()
cv2.destroyAllWindows()