/**
 * strings.js: every Korean word the lab kit shows, in one table (LabKit.T).
 * The kit's code is English; only the words the learner reads are Korean (polite style, short sentences).
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  LabKit.T = {
    // replay of a class run
    openReplay: '3D 재생 열기',
    classRun: '강의실 실행 기록(class run)',
    replayNote: '강의실 서버(MuJoCo 3.17.0)가 예제를 실행하며 남긴 기록입니다. mj_step 장면은 시뮬레이션 시간 1초에 30장으로 줄여 기록했습니다.',
    forwardOnly: '시간이 흐르지 않는 장면(mj_forward로 자세만 바꾼 장면)은 계산한 순서대로 넘겨 봅니다.',
    allScenes: (n) => `모든 장면 나란히(${n}개)`,
    sceneOption: (i, frames, dt) => `장면 ${i}: ${frames}프레임, timestep ${dt}초`,
    sceneLabel: '장면',
    order: '계산 순서',
    skippedScenes: (n) => `MjData가 16개를 넘어 ${n}개는 기록하지 않았습니다.`,
    evicted: '열어 둔 3D 화면이 많아 이 화면을 닫았습니다. 다시 열 수 있습니다.',

    // timeline
    play: '재생',
    pause: '일시정지',
    home: '처음 시점',
    speed: '빠르기',
    speedOption: (x) => `${x}배`,
    timeLabel: '시간',
    seconds: '초',
    degrees: '도',
    timeSlider: '재생 위치',
    dragHint: '그림을 끌면 돌려 볼 수 있습니다. Ctrl 키를 누른 채 휠을 굴리면 확대합니다.',

    // live scenes
    startScene: '실험 시작',
    startSceneNote: 'MuJoCo 엔진(WebAssembly, 약 11MB)을 받아 이 브라우저에서 계산합니다.',
    loading: '불러오는 중입니다.',
    computing: '계산 중입니다.',
    resetValues: '처음 값으로',
    computedIn: (ms) => `브라우저 계산 ${ms}ms (MuJoCo 3.17.0 WebAssembly)`,
    printed: '이 값으로 영문판 코드를 실행하면 나오는 출력',
    sourceNote: (file) => `XML과 처음 값은 영문판 ${file}에서 가져왔습니다.`,
    provisionalNote: '8장 영문판이 아직 없어 교재 8.3절의 처음 값을 씁니다.',

    // errors (short Korean sentences shown in the block)
    fetchFailed: (path) => `파일(${path})을 불러오지 못했습니다.`,
    noWebgl: '이 브라우저에서는 3D 그림(WebGL)을 쓸 수 없습니다.',
    noThree: '3D 라이브러리(three.js)를 불러오지 못했습니다.',
    noWasm: '이 화면에서는 WebAssembly를 실행할 수 없습니다.',
    noDynamic: '이 화면에서는 MuJoCo가 쓰는 함수를 만들 수 없습니다.',
    mujocoFailed: 'MuJoCo 엔진을 불러오지 못했습니다.',
    noSource: '이 실험의 처음 값이 페이지에 없습니다.',
    failedPrefix: '문제가 생겼습니다.',

    // b15_position_kp
    b15: {
      target: '목표 각도(ctrl)',
      kp: (i) => `kp ${i}`,
      dampratio: 'dampratio(오른쪽 그래프)',
      duration: '시뮬레이션 시간',
      modeUndamped: 'kp만(감쇠 없음)',
      modeDamped: 'kp와 dampratio',
      plotUndamped: 'kp만(감쇠 없음)',
      plotDamped: (d) => `kp와 dampratio=${d}`,
      xLabel: '시간(초)',
      yLabel: '관절 각도(도)',
      targetLine: (d) => `목표 ${d}도`,
      maxNote: (v) => `최대 ${v}도`,
      lastNote: (v) => `끝 ${v}도`,
      hint: '세 진자는 kp만 다릅니다. 점선이 목표 각도입니다.',
    },
    // b19_timestep
    b19: {
      dt: (i) => `timestep ${i}`,
      stiffness: '용수철 강성 k',
      mass: '공의 질량 m',
      x0: '처음 당긴 거리',
      duration: '시뮬레이션 시간',
      row: (dt, hw) => `timestep ${dt}초, hω ${hw}`,
      stable: '흔들림 유지(hω < 2)',
      unstable: '흔들림 커짐(hω ≥ 2)',
      theoryLine: (v) => `이론 최대 ${v}m`,
      farthestNote: (v) => `가장 멀리 ${v}m`,
      xLabel: '시간(초)',
      yLabel: '위치 x(m)',
      clamped: (v) => `화면 밖 x = ${v}m`,
      hint: '세 줄은 같은 공과 용수철이고 timestep만 다릅니다. 주황색 세로 막대가 처음 당긴 자리입니다.',
    },
    // b10_ik2_analytic
    b10: {
      x: '목표 x', y: '목표 y', upper: '위팔 길이', fore: '아래팔 길이',
      reach: (a, b) => `닿는 곳(고리): 반지름 ${a} ~ ${b}m`,
      answer: (i, s, e) => `답 ${i}: 어깨 ${s}도, 팔꿈치 ${e}도`,
      none: '답 없음: 목표가 닿는 고리 밖에 있습니다.',
      target: '목표',
      plotTitle: '거리 r에 따른 cos θ2. 1과 -1 사이여야 팔꿈치 각이 있습니다.',
      xLabel: '어깨에서 목표까지 거리 r(m)',
      yLabel: 'cos θ2',
      plus1: '+1: 팔을 다 편 자세',
      minus1: '-1: 팔을 다 접은 자세',
      hint: '그림 위를 누르거나 끌면 목표가 옮겨 갑니다. 재생하면 팔이 0도 자세에서 답 자세로 움직입니다.',
      checkNote: '검산 오차(check error)는 10⁻¹⁵m보다 작은 반올림 오차입니다. 삼각 함수의 마지막 자리 계산이 numpy와 브라우저에서 조금 달라, 이 자릿수는 파이썬 출력과 다를 수 있습니다. 각도와 답의 개수는 같습니다.',
      axisX: 'x(m)', axisY: 'y(m)',
    },
    // b09_q_effect
    b09: {
      q: (i) => `Q ${i}`,
      noise: '실제 센서 잡음 σ',
      rSigma: '필터가 믿는 잡음 √R',
      after: '100번째부터 벽까지 거리',
      seed: '난수 씨앗(seed)',
      head: ['Q(m²)', '1cm 안으로 들어오기', '마지막 40번의 흔들림', '안정된 K'],
      catchUp: (n) => `${n}번 만에`,
      never: '못 들어옴',
      plotEstimate: '측정(점)과 Q별 추정(선). 100번째에서 벽이 움직입니다.',
      plotGain: '칼만 이득 K',
      xLabel: '측정 번호 n',
      yEstimate: '거리(m)',
      measured: '측정 z',
      truth: '참값',
      robot: '로봇',
      wall: (v) => `벽(참값 ${v}m)`,
      step: (n) => `측정 ${n} / 200`,
      axis: '로봇에서 벽까지 거리(m)',
      hint: '로봇이 벽까지 거리를 200번 잽니다. 색 막대 다섯 개는 Q만 다른 필터 다섯 개의 추정입니다.',
    },
  };
  if (typeof module === 'object' && module.exports) module.exports = LabKit;
})(typeof window !== 'undefined' ? window : globalThis);
