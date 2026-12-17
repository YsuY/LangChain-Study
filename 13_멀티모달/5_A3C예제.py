import torch.multiprocessing as mp
import random
import numpy as np
import torch
from torch import nn
from torch.distributions import Categorical
import gymnasium as gym
from queue import Empty


# Actor-Critic 신경망
class Net(nn.Module):
    # 신경망 구조 초기화
    def __init__(self):
        super().__init__()
        # Actor와 Critic의 공통 신경망
        self.body = nn.Sequential(
            # 입력 특성 4개를 은닉층 뉴런 64개로 변환 (4 -> 64)
            nn.Linear(4, 64),
            # ReLU 활성화 함수 적용: 음수는 0으로, 양수는 그대로 전달
            nn.ReLU()
        )
        # Actor: 은닉층의 64개 값을 받아 행동 2개의 점수(logits) 출력
        self.actor = nn.Linear(64, 2)
        # Critic: 은닉층의 64개 값을 받아 현재 상태의 가치 1개 출력
        self.critic = nn.Linear(64, 1)

    # 입력값을 신경망으로 전달하고 결과 반환
    # x: 가공 전 상태 정보 4개
    # h: 신경망이 가공한 특징값 64개
    def forward(self, x):
        h = self.body(x)
        # Actor: 행동별 점수 반환 / Critic: 상태 가치 반환
        # squeeze(-1): Critic 출력의 마지막 크기 1인 차원 제거
        return self.actor(h), self.critic(h).squeeze(-1)


# SharedAdam: 여러 Worker가 Adam 옵티마이저의 내부 상태를 공유하도록 만든 클래스
# Adam은 과거 기울기의 이동평균을 저장하므로, 이 값들도 공유 메모리에 저장
class SharedAdam(torch.optim.Adam):
    # 옵티마이저 초기화
    def __init__(self, params, lr=0.0003):
        super().__init__(params, lr=lr)
        # 옵티마이저가 관리하는 파라미터 그룹 순회
        for group in self.param_groups:
            # 각 파라미터의 Adam 상태 초기화
            for p in group['params']:
                state = self.state[p]
                # step: 해당 파라미터의 업데이트 횟수
                state['step'] = torch.zeros((), dtype=torch.float32).share_memory_()
                # exp_avg: 기울기의 1차 이동평균
                state['exp_avg'] = torch.zeros_like(p).share_memory_()
                # exp_avg_sq: 기울기 제곱의 2차 이동평균
                state['exp_avg_sq'] = torch.zeros_like(p).share_memory_()


# 학습된 모델의 성능을 별도의 환경에서 평가하는 함수
# @torch.no_grad(): 평가 중 기울기를 계산하지 않음
@torch.no_grad()
def evaluate(net, episodes=10, seed=30000):
    # 평가용 CartPole 환경 생성
    env = gym.make('CartPole-v1')
    # 신경망을 평가 모드로 전환
    net.eval()
    # 각 평가 에피소드의 점수 저장
    scores = []

    try:
        # 지정한 에피소드 수만큼 평가
        for ep in range(episodes):
            # 환경 초기화
            obs, _ = env.reset(seed=seed + ep)
            # 에피소드 종료 여부
            done = False
            # 누적 보상
            score = 0.0

            # 에피소드가 종료될 때까지 반복
            while not done:
                # 현재 상태를 Tensor로 변환
                x = torch.tensor(obs, dtype=torch.float32)
                # Actor의 행동 점수 계산
                logits, _ = net(x)
                # 가장 높은 점수를 가진 행동 선택 (Greedy 정책)
                action = int(logits.argmax().item())
                # 선택한 행동을 환경에 적용
                obs, reward, terminated, truncated, _ = env.step(action)
                # 누적 보상 계산
                score += reward
                # 종료 또는 시간 제한 도달 여부 확인
                done = terminated or truncated

            # 해당 에피소드의 점수 저장
            scores.append(score)
    finally:
        # 평가용 환경 종료
        env.close()

    # 전체 평가 에피소드의 평균 점수 반환
    return float(np.mean(scores))


# A3C 학습 함수
# Worker 하나가 CartPole 환경에서 경험을 수집하고 Global Network를 업데이트하는 함수
def worker(rank, global_net, optimizer, lock, queue, episodes=2000, gamma=0.99, n_steps=20):
    # Worker마다 다른 랜덤 시드 설정
    torch.manual_seed(100 + rank)
    random.seed(100 + rank)
    # CartPole 환경 생성
    env = gym.make('CartPole-v1')
    # Worker가 사용할 Local Network 생성
    local = Net()
    # optimizer: main()에서 생성한 SharedAdam을 전달받아 사용

    # 지정한 에피소드 수만큼 반복
    for ep in range(episodes):
        # Global Network의 가중치를 Local Network에 복사
        # 복사하는 동안 다른 Worker의 업데이트를 막음
        with lock:
            local.load_state_dict(global_net.state_dict())

        # 환경 초기화
        obs, _ = env.reset(seed=1000 + rank * 100 + ep)
        # 에피소드 종료 여부
        done = False
        # 누적 보상
        score = 0

        # 에피소드가 종료될 때까지 반복
        while not done:
            # 선택한 행동의 로그 확률 저장
            logps = []
            # Critic이 예측한 상태 가치 저장
            values = []
            # 실제로 받은 보상 저장
            rewards = []
            # 정책의 엔트로피 저장
            entropies = []

            # 최대 n_steps번 환경과 상호작용
            for _ in range(n_steps):
                # 현재 상태를 Tensor로 변환
                x = torch.tensor(obs, dtype=torch.float32)
                # Local Network에 현재 상태 입력
                # logits: Actor의 행동 점수 / v: Critic의 상태 가치
                logits, v = local(x)
                # Actor의 출력으로 행동 확률 분포 생성
                dist = Categorical(logits=logits)
                # 행동 확률에 따라 행동 선택
                a = dist.sample()
                # 선택한 행동을 환경에 적용
                nxt, r, terminated, truncated, _ = env.step(a.item())

                # 선택한 행동의 로그 확률 저장
                logps.append(dist.log_prob(a))
                # Critic의 상태 가치 저장
                values.append(v)
                # 행동 확률 분포의 엔트로피 저장
                entropies.append(dist.entropy())
                # 실제 보상 저장
                rewards.append(r)

                # 누적 보상 계산
                score += r
                # 현재 상태를 다음 상태로 변경
                obs = nxt
                # 종료 또는 시간 제한 도달 여부 확인
                done = terminated or truncated

                # 종료되면 n-step 수집 중단
                if done:
                    break

            # n-step 이후 상태의 가치 추정
            # 실제 종료(terminated)라면 미래 가치 0
            # 시간 제한(truncated)으로 종료된 경우에는 미래 가치 추정
            with torch.no_grad():
                bootstrap = (
                    0.0 if terminated
                    else local(torch.tensor(obs, dtype=torch.float32))[1].item()
                )

            # n-step Return을 저장할 리스트
            targets = []
            # 마지막 상태의 추정 가치로 초기화
            R = bootstrap

            # 보상을 역순으로 계산
            for r in reversed(rewards):
                # n-step Return 계산
                R = r + gamma * R
                # 앞쪽에 삽입해서 원래 시간 순서 유지
                targets.insert(0, R)

            # 계산한 Return을 Tensor로 변환
            targets = torch.tensor(targets, dtype=torch.float32)
            # Critic의 상태 가치들을 하나의 Tensor로 결합
            values = torch.stack(values)
            # 행동 로그 확률들을 하나의 Tensor로 결합
            logps = torch.stack(logps)
            # Advantage 계산: n-step Return - Critic의 상태 가치
            advantages = targets - values

            # Actor 손실: 좋은 행동의 선택 확률을 높이도록 학습
            # detach(): Actor 손실을 통해 Critic의 가치 예측값으로 기울기가 전달되지 않도록 함
            actor_loss = -(logps * advantages.detach()).mean()
            # Critic 손실: 예측한 상태 가치와 n-step Return의 차이를 줄이도록 학습
            critic_loss = advantages.square().mean()
            # 엔트로피 보너스: 행동 선택이 지나치게 한쪽으로 치우치는 것을 방지
            entropy_bonus = torch.stack(entropies).mean()

            # 전체 손실 = Actor 손실 + Critic 손실 - 엔트로피 보너스
            # Critic 손실에 0.5를 곱해 전체 손실에 반영
            loss = actor_loss + 0.5 * critic_loss - 0.01 * entropy_bonus

            # Local Network의 기존 기울기 초기화
            local.zero_grad()
            # 역전파로 기울기 계산
            loss.backward()
            # 기울기가 지나치게 커지는 현상 방지
            torch.nn.utils.clip_grad_norm_(local.parameters(), 5)

            # Global Network 업데이트
            with lock:
                # Global Network에 남아 있는 기존 기울기 초기화
                optimizer.zero_grad()

                # Local Network에서 계산한 기울기를 Global Network의 파라미터에 복사
                for gp, lp in zip(global_net.parameters(), local.parameters()):
                    gp.grad = lp.grad.detach().clone() if lp.grad is not None else None

                # Global Network의 가중치 업데이트
                optimizer.step()
                # 업데이트된 Global Network의 가중치를 Local Network에 다시 복사
                local.load_state_dict(global_net.state_dict())

        # Worker가 하나의 에피소드를 완료할 때마다 학습 결과를 Queue에 전달
        # rank: Worker 번호 / ep + 1: 에피소드 번호 / score: 누적 보상
        # queue.put(): 데이터를 Queue에 저장
        queue.put((rank, ep + 1, score))

    # 학습 환경 종료
    env.close()


# A3C 전체 학습을 관리하는 메인 함수
def main():
    # set_start_method(): 프로세스를 시작하는 방식 설정
    # spawn: 새로운 파이썬 프로세스를 독립적으로 생성
    # force=True: 프로세스 시작 방식이 이미 설정되어 있어도 강제로 재설정
    mp.set_start_method('spawn', force=True)

    # Global Network 초기화의 재현성을 위한 랜덤 시드 설정
    torch.manual_seed(2026)
    # 모든 Worker가 공유할 공통 신경망 생성
    global_net = Net()
    # 여러 프로세스가 같은 신경망 가중치를 공유하게 함
    global_net.share_memory()

    # 모든 Worker가 공유할 Adam 옵티마이저 생성
    # lr=0.0003: 학습률
    optimizer = SharedAdam(global_net.parameters(), lr=0.0003)

    # Lock: 여러 Worker가 동시에 Global Network의 가중치를 수정하지 못하도록 함
    # ex) 한 Worker가 가중치를 업데이트하는 동안 다른 Worker는 업데이트가 끝날 때까지 대기
    lock = mp.Lock()
    # Queue: 여러 프로세스 사이에서 데이터를 주고받기 위한 자료 구조
    # Worker가 수집한 학습 결과를 메인 프로세스에 FIFO 방식으로 전달
    queue = mp.Queue()

    # Worker 프로세스 2개 생성
    # 각각 worker() 함수를 실행하며 i는 Worker 번호(0, 1)
    # 모든 Worker는 같은 global_net, optimizer, lock, queue를 전달받음
    workers = [
        mp.Process(target=worker, args=(i, global_net, optimizer, lock, queue))
        for i in range(2)
    ]

    # Worker 프로세스 하나씩 실행
    for p in workers:
        # start(): 프로세스 시작 요청. 다른 Worker의 학습이 끝날 때까지 기다리지 않음
        p.start()

    # Queue에서 전달받은 학습 결과를 저장할 리스트
    records = []
    # 지금까지 평가한 모델 중 가장 높은 평균 점수
    best_score = -float('inf')
    # 최고 성능 모델이 저장된 시점의 누적 에피소드 수
    best_at = None
    # 전체 400개 에피소드 결과를 수집할 때마다 모델 평가
    checkpoint_interval = 400

    try:
        # Worker 2개 × 에피소드 2000개 = 총 4000개 결과 수집
        for _ in range(4000):
            try:
                # queue.get(): Worker가 Queue에 넣은 데이터를 하나 꺼냄
                # timeout=180: 데이터가 없으면 최대 180초 동안 대기
                record = queue.get(timeout=180)
            except Empty:
                # 180초 동안 결과를 받지 못하면 오류 발생
                raise RuntimeError('Worker 결과 대기 시간 초과. Worker 오류를 확인하세요.')

            # 전달받은 학습 결과 저장
            records.append(record)

            # 400개 결과를 수집할 때마다 현재 모델 평가
            if len(records) % checkpoint_interval == 0:
                # 평가 중 Global Network가 변경되지 않도록 가중치 복사
                with lock:
                    snapshot = Net()
                    snapshot.load_state_dict(global_net.state_dict())

                # 복사한 모델로 10개 에피소드 평가
                mean_score = evaluate(snapshot, episodes=10)
                print(f'Collected {len(records)}/4000 | evaluation={mean_score:.2f}')

                # 이전 최고 평가 점수보다 높으면 최고 모델 갱신
                if mean_score > best_score:
                    best_score = mean_score
                    best_at = len(records)
                    # 최고 성능 모델의 가중치 저장
                    torch.save(snapshot.state_dict(), 'a3c_best.pt')
                    print(f'  ★ Best model saved: {best_score:.2f}')

    finally:
        # join(): Worker 프로세스가 종료될 때까지 최대 30초 대기
        for p in workers:
            p.join(timeout=30)

        # 아직 종료되지 않은 Worker 강제 종료
        for p in workers:
            # is_alive(): 프로세스가 아직 실행 중인지 확인
            if p.is_alive():
                p.terminate()
                p.join()

    # np.save(): NumPy 배열을 파일로 저장
    # records에는 (Worker 번호, 에피소드 번호, 점수)가 저장되어 있음
    np.save('a3c_scores.npy', np.array(records, dtype=float))

    # torch.save(): 학습이 완료된 Global Network의 가중치를 파일로 저장
    # state_dict(): 신경망의 가중치와 편향 등의 상태를 담은 딕셔너리 반환
    torch.save(global_net.state_dict(), 'a3c_cartpole.pt')

    # 마지막으로 수집된 10개 에피소드의 평균 점수 계산
    # x[2]: (Worker 번호, 에피소드 번호, 점수) 중 세 번째 값인 점수
    print('A3C finished, mean of last 10 records:', np.mean([x[2] for x in records[-10:]]))

    # 분석을 위해 학습 결과를 NumPy 배열로 변환
    records = np.array(records, dtype=float)

    # Worker 0과 Worker 1의 학습 결과를 각각 분석
    for rank in [0, 1]:
        # 해당 Worker의 학습 결과만 선택
        data = records[records[:, 0] == rank]
        # 에피소드 번호를 기준으로 오름차순 정렬
        data = data[np.argsort(data[:, 1])]
        # 각 에피소드의 점수만 추출
        scores = data[:, 2]

        print(f'\nWorker {rank}')
        # 처음 100개 에피소드의 평균 점수
        print('처음 100회 평균:', scores[:100].mean())
        # 중간 100개 에피소드의 평균 점수
        print('중간 100회 평균:', scores[950:1050].mean())
        # 마지막 100개 에피소드의 평균 점수
        print('마지막 100회 평균:', scores[-100:].mean())
        # 해당 Worker가 기록한 최고 점수
        print('최고 점수:', scores.max())

    # 학습이 완료된 최종 Global Network의 성능 평가
    final_model = Net()
    final_model.load_state_dict(global_net.state_dict())
    # 최종 모델을 30개 에피소드에서 평가하고 평균 점수 출력
    print(f'\nFinal model evaluation (30 episodes): {evaluate(final_model, 30):.2f}')

    # 학습 중 저장한 최고 평가 모델이 있다면 최종 모델과 비교
    if best_at is not None:
        # 최고 평가 모델의 가중치 불러오기
        best_model = Net()
        best_model.load_state_dict(torch.load('a3c_best.pt', map_location='cpu', weights_only=True))
        # 최고 평가 모델이 저장된 시점 출력
        print(f'Best checkpoint at {best_at} collected episodes')
        # 최고 평가 모델을 30개 에피소드에서 평가하고 평균 점수 출력
        print(f'Best model evaluation (30 episodes): {evaluate(best_model, 30):.2f}')


# 현재 파일을 직접 실행했을 때만 main() 실행
# Windows의 multiprocessing spawn 방식에서 필요한 실행 조건
if __name__ == '__main__':
    main()