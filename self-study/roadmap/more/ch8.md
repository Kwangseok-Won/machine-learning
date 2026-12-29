---
key: ch8
base: robotics/ch8/page/kalman.html
lessons: probability; derivatives; kalman-filter
pointers: s1 > probability-averaging; s3 > probability-covariance; s3 > derivatives-window; s4 > kalman-filter-node; s5 > kalman-filter-faults
written: 2026-12-29
---

앞의 본문은 분산(variance)과 공분산(covariance)을 이미 아는 숫자로 두고 필터를 만들었습니다. 공분산을 측정값에서 계산하거나 확률을 개수로 세어 보는 대목, 실제 로봇에서 필터를 켜는 대목은 교안에 없습니다. 첫째와 둘째 절은 그 계산을 작은 표와 짧은 프로그램으로 채웁니다. 셋째 절은 ROS 2의 센서 융합(sensor fusion) 노드(node)에 설정을 주고, 센서가 고장 났을 때의 답을 봅니다.

\(P\)나 \(R\)의 대각선 밖 칸이 낯설면 첫째 절의 [표 계산](lesson:probability#covariance)부터 읽습니다. 11장의 점유 격자(occupancy grid)와 파티클 필터(particle filter) 앞에서는 [조건부 확률(conditional probability)](lesson:probability#bayes)을 읽습니다. 엔코더나 위치에서 속도를 직접 계산할 일이 생기면 둘째 절을, 바퀴와 IMU를 합칠 일이 생기면 셋째 절을 폅니다.
