---
id: ch15-sessions
title: 수업의 다섯 차시와 이 페이지
title_en: The five class sessions and this page
source: own
minutes: 10
words: kp
summary: 수업에서 배운 것을 이 사이트의 어디에서 더 읽을 수 있는지 찾는 표입니다. 차시마다 한 장 정리와 확인 문제가 교안의 몇 쪽에 있는지도 적었습니다.
---

> **자료** 2026년 12월 15일과 16일 수업의 교안(학습과 현장 1일차, 추가 자료판) [4쪽](deck:learn1b#4)부터 [128쪽](deck:learn1b#128)까지와 교재 3권 [15장](book:15)에서 정리했습니다.

수업은 상자 하나를 집어 다른 곳에 내려놓는 로봇을 시뮬레이션으로 만들었습니다([교안 4쪽](deck:learn1b#4)). 1차시에 손가락이 둘인 집게(gripper)를 만듭니다. 2차시에 얼마나 세게 쥐어야 하는지 계산합니다. 3차시에 집게를 팔에 달고, 상자를 집을 자세를 정합니다. 4차시에 손이 지나갈 길을 만들고, 힘을 재며 부드럽게 내려놓습니다. 5차시에 이 단계들을 **상태 기계**(state machine)로 잇습니다. 상태 기계는 한 번에 한 단계에만 머물고, 조건이 맞으면 다음 단계로 넘어가는 구조입니다.

결과는 스무 번의 시도로 쟀습니다. 재는 값은 늘 조금 틀리므로, 상자의 위치를 1cm쯤, 방향을 5°쯤 틀리게 알려 주었습니다. 첫 시도에 18번 성공했고, 실패한 두 번도 다시 시도해서 성공했습니다. 상자는 놓으려던 자리에서 평균 10.4mm, 가장 멀 때 20.7mm 벗어났습니다([교안 103쪽](deck:learn1b#103)).

**성공률(success rate)을 적을 때는 언제까지 셌는지 밝힙니다.** 상자 놓기 실험 20건을 두 번 채점합니다. 첫 시도만 보면 18/20, 곧 90%입니다. 다시 시도할 기회까지 주면 20/20, 곧 100%입니다. 나중에 성공한 두 건도 첫 시도에서는 실패했습니다. 두 점수의 분모는 모두 처음에 정한 20건입니다.

1일차 HTML 검토본의 1~5차시는 7, 30, 55, 85, 113쪽에서 시작합니다. 같은 주제를 추가 자료판에서 찾으려면 [집게 7쪽](deck:learn1b#7), [마찰(friction) 26쪽](deck:learn1b#26), [잡는 자세(grasp pose) 44쪽](deck:learn1b#44), [경로와 센서 68쪽](deck:learn1b#68), [상태 기계 89쪽](deck:learn1b#89)을 차례로 엽니다. 아래 표의 쪽수는 추가 자료판 기준입니다.

### 찾아가기 {#ch15-sessions-map}

수업에서 배운 것마다 더 읽을 곳을 적은 표입니다. 교안은 그 이야기의 첫 쪽과 마지막 쪽을 적었습니다. 더 읽을 곳에 장이나 페이지의 이름이 없으면 이 페이지 안의 자리입니다.

| 차시 | 배운 것 | 교안 | 더 읽을 곳 |
| --- | --- | --- | --- |
| 1 | 밀기와 잡기의 차이, 로봇이 풀 일곱 가지 문제 | [8쪽](deck:learn1b#8)~[9쪽](deck:learn1b#9) | [여섯 모듈로 나누기](lesson:classical-pick#modules) |
| 1 | 손의 생김새 세 가지와 실제 제품 | [10쪽](deck:learn1b#10)~[11쪽](deck:learn1b#11), [21쪽](deck:learn1b#21) | [집게의 종류](lesson:grasping#gripper) |
| 1 | MuJoCo로 집게 만들기, 쥐는 힘을 정하는 `forcerange` | [12쪽](deck:learn1b#12)~[20쪽](deck:learn1b#20) | [4장 16차시의 액추에이터](page:ch4#s16) |
| 2 | 미끄러지지 않을 조건과 최소로 쥐는 힘 | [27쪽](deck:learn1b#27)~[29쪽](deck:learn1b#29) | [쥐는 힘](lesson:grasping#grip-force), [마찰 원뿔 그림 풀이의 6절](page:cone#grip) |
| 2 | 시험대에서 들어 보며 식을 확인하기 | [30쪽](deck:learn1b#30)~[32쪽](deck:learn1b#32) | 마찰 원뿔 그림 풀이의 [4절](page:cone#bench)과 [5절](page:cone#pyramid) |
| 2 | 마찰 원뿔 | [33쪽](deck:learn1b#33)~[36쪽](deck:learn1b#36) | [마찰 원뿔 그림 풀이](page:cone#contact), [마찰 원뿔에서 가져올 것](lesson:grasping#cone) |
| 2 | 세게 쥐기만 하면 안 되는 까닭과 안전율 | [37쪽](deck:learn1b#37)~[38쪽](deck:learn1b#38) | [쥐는 힘](lesson:grasping#grip-force) |
| 3 | 팔에 집게를 달고 두 계산을 맞춰 보기 | [45쪽](deck:learn1b#45)~[48쪽](deck:learn1b#48) | 3장의 [순기구학](page:day2#s33)과 [MuJoCo로 검산하기](page:day2#s39) |
| 3 | 제 무게에 처지는 팔과 `gravcomp` | [49쪽](deck:learn1b#49)~[50쪽](deck:learn1b#50) | [12장의 앞먹임(피드포워드)](page:ch12#s15-9), [계산 토크 제어](lesson:impedance-control#computed-torque) |
| 3 | 집는 자세, 손목을 덜 돌리는 요 | [51쪽](deck:learn1b#51)~[54쪽](deck:learn1b#54) | [grasp를 숫자로 적기](lesson:grasping#grasp), [요와 손가락 방향](lesson:classical-pick#yaw) |
| 3 | 10cm 위에서 내려가기, 팔이 닿는지 확인하기 | [55쪽](deck:learn1b#55)~[56쪽](deck:learn1b#56) | [쥐는 자리와 경유점](lesson:classical-pick#waypoints), [역기구학과 답 고르기](lesson:classical-pick#ik) |
| 3 | 깊이 영상에서 점을 모아 상자의 방향 찾기 | [57쪽](deck:learn1b#57)~[60쪽](deck:learn1b#60) | [픽셀에서 3차원 위치로](lesson:classical-pick#depth), [요와 손가락 방향](lesson:classical-pick#yaw), [9장 7차시](page:ch9#s7) |
| 3 | 후보를 만들고 거르고 점수 매기기 | [61쪽](deck:learn1b#61) | [얼마나 잘 버티나](lesson:grasping#quality), [고른 grasp를 실행하기까지](lesson:grasping#execute) |
| 3 | 3D 카메라로 뒤섞인 물건 집기 | [62쪽](deck:learn1b#62) | [어디서 실패하나](lesson:grasping#failures) |
| 4 | 손끝을 곧게 잇는 길과 관절을 곧게 잇는 길 | [69쪽](deck:learn1b#69)~[73쪽](deck:learn1b#73) | [경유점 사이의 길](lesson:classical-pick#path), [13장의 두 가지 길](page:ch13#s19-5) |
| 4 | 손가락의 접촉 센서로 잡았는지 알기 | [74쪽](deck:learn1b#74)~[76쪽](deck:learn1b#76) | [실행하며 확인하기](lesson:classical-pick#run), [힘을 재는 자리](lesson:impedance-control#sensors) |
| 4 | 손목 센서로 무게와 치우침 알기 | [77쪽](deck:learn1b#77)~[78쪽](deck:learn1b#78) | [힘을 재는 자리](lesson:impedance-control#sensors), [무게중심에서 벗어나 쥐면](lesson:grasping#torque) |
| 4 | 탁자를 kp만큼 누르는 위치 제어 | [79쪽](deck:learn1b#79)~[81쪽](deck:learn1b#81) | [접촉과 위치 제어](lesson:impedance-control#contact), [임피던스 제어](lesson:impedance-control#impedance) |
| 4 | 닿으면 멈추는 가드 이동 | [80쪽](deck:learn1b#80)~[81쪽](deck:learn1b#81) | [닿으면 멈추기](lesson:impedance-control#guarded) |
| 4 | 실제 센서의 잡음과 로봇의 힘 제어 기능 | [82쪽](deck:learn1b#82) | [힘을 재는 자리](lesson:impedance-control#sensors), [축마다 위치와 힘을 나누기](lesson:impedance-control#hybrid) |
| 5 | 집고 놓기를 상태 기계로 | [90쪽](deck:learn1b#90)~[102쪽](deck:learn1b#102) | [실행하며 확인하기](lesson:classical-pick#run) |
| 5 | 스무 번 시도하기, 놓인 자리의 오차 | [103쪽](deck:learn1b#103)~[104쪽](deck:learn1b#104) | [성공률과 실패 나누기](lesson:classical-pick#success) |
| 5 | 실패 하나를 뜯어보기 | [105쪽](deck:learn1b#105)~[108쪽](deck:learn1b#108) | [쌓이는 오차](lesson:classical-pick#errors), [성공률과 실패 나누기](lesson:classical-pick#success) |
| 5 | MoveIt으로 장애물 피하기 | [109쪽](deck:learn1b#109)~[111쪽](deck:learn1b#111) | [13장의 표본 기반 계획](page:ch13#s18-5), [MoveIt 2가 요청 하나를 처리하는 순서](lesson:motion-planning#moveit), [MoveIt Task Constructor로 묶기](lesson:classical-pick#mtc) |
| 5 | 현장에서 순서를 관리하는 행동 트리 | [112쪽](deck:learn1b#112) | 13장의 [행동 트리](lesson:path-planning#tree)에 설명이 있고, 짧은 뜻과 영어 글이 [용어 기준 페이지](page:hbkb)의 행동 트리 줄에 있습니다 |
| 부록 | A. 신경망으로 잡을 곳 찾기 | [120쪽](deck:learn1b#120)~[121쪽](deck:learn1b#121) | [계산으로 고르기와 배워서 고르기](lesson:grasping#learned) |
| 부록 | B. 잡기 계획과 작업 계획 도구 | [122쪽](deck:learn1b#122)~[123쪽](deck:learn1b#123) | [MoveIt Task Constructor로 묶기](lesson:classical-pick#mtc) |
| 부록 | C. 흡착 컵이 드는 힘 | [124쪽](deck:learn1b#124)~[125쪽](deck:learn1b#125) | [흡착 컵의 힘](lesson:grasping#gripper) |
| 부록 | D. 손끝의 촉각 센서 | [126쪽](deck:learn1b#126)~[127쪽](deck:learn1b#127) | 이 사이트에는 더 적은 것이 없습니다 |

### 교안에서 바로 찾기 {#ch15-sessions-deck}

복습할 때 자주 여는 쪽입니다. 한 장 정리는 그 차시의 식과 숫자를 한 쪽에 모은 것이고, 수식 풀이는 식이 왜 그런 모양인지 적은 쪽입니다. 용어 사전은 [117쪽](deck:learn1b#117)부터 [119쪽](deck:learn1b#119)까지입니다.

| 차시 | 한 장 정리 | 직접 실행 | 확인 문제 | 수식 풀이 |
| --- | --- | --- | --- | --- |
| 1 | [24쪽](deck:learn1b#24) | [22쪽](deck:learn1b#22) | [23쪽](deck:learn1b#23) | [25쪽](deck:learn1b#25) |
| 2 | [41쪽](deck:learn1b#41) | [39쪽](deck:learn1b#39) | [40쪽](deck:learn1b#40) | [42쪽](deck:learn1b#42)~[43쪽](deck:learn1b#43) |
| 3 | [65쪽](deck:learn1b#65) | [63쪽](deck:learn1b#63) | [64쪽](deck:learn1b#64) | [66쪽](deck:learn1b#66)~[67쪽](deck:learn1b#67) |
| 4 | [85쪽](deck:learn1b#85) | [83쪽](deck:learn1b#83) | [84쪽](deck:learn1b#84) | [86쪽](deck:learn1b#86)~[88쪽](deck:learn1b#88) |
| 5 | [115쪽](deck:learn1b#115) | [113쪽](deck:learn1b#113) | [114쪽](deck:learn1b#114) | [116쪽](deck:learn1b#116) |

교재는 1차시가 [15.1절](book:15.1), 2차시가 [15.2절](book:15.2), 3차시가 [15.3절](book:15.3)입니다. 4차시는 [15.4절](book:15.4), [15.5절](book:15.5), [15.6절](book:15.6)이고, 5차시는 [15.7절](book:15.7)과 [15.8절](book:15.8)입니다. 교안은 MoveIt을 교재의 15.9절이라고 적습니다. 공개된 원고에는 아직 그 절이 없고, 15.9절은 장의 정리입니다. MoveIt은 교안과 13장의 [MoveIt 2](lesson:motion-planning#moveit)에서 읽습니다.

### 수업보다 더 나아간 것 {#ch15-sessions-beyond}

이 페이지에는 15장 수업에서 하지 않았거나 이름만 나온 내용도 있습니다. 수업을 복습하는 것이 목적이라면 처음에는 건너뛰어도 됩니다.

- 2절 [잡기 계획(grasp planning)](lesson:grasping): 두 손가락이 마주 보는지를 각도로 확인하는 방법, 물체를 어느 쪽으로 밀어도 버티는지 따지는 방법, 잡을 곳을 신경망(neural network)으로 고른 연구들
- 3절 [집고 놓기(pick-and-place)](lesson:classical-pick): 사진의 색으로 물체를 찾는 계산, 단계마다 생기는 오차를 미리 더해 보는 표, 성공률(success rate) 숫자를 얼마나 믿을 수 있는지
- 4절 [힘 제어(force control)와 임피던스 제어(impedance control)](lesson:impedance-control): 모터의 토크(torque)를 직접 명령하는 팔, 잰 힘으로 위치를 정하는 제어, 관절의 토크로 충돌(collision)을 알아차리는 방법
