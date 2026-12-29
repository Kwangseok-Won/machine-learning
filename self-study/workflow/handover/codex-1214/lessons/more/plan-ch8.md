# Plan: 「더 알아보기」 of ch8 from probability, derivatives, kalman-filter

Read to their ends: base page kalman.html (sections before, s1 to s5, terms, quiz), the three lessons. The subsections of the base page have no ids: links go to #s1 ... #s5.

## probability

| part of the lesson | what the site says already | in / shortened / out | reason |
| --- | --- | --- | --- |
| hook: ten readings, mean, deviation, variance, standard deviation | ch8#s1 (8.1): mean, sigma, variance, 10000 gyro readings; RMS from three errors | out | same; the table for two values below computes a variance by hand anyway |
| fold N and N-1 | nowhere | in, two sentences inside covariance | np.std divides by N, np.cov by N-1: the reader meets it when measuring R |
| probability, histogram, density, bell curve, formula | ch8#s1: gyro_hist, formula, area 1 | out | same |
| central limit theorem | nowhere | out | the page needs no reason for the bell; what matters is where it fails |
| outliers (glass, black surface) | ch8#s5 gating with NIS | shortened: one paragraph in margin | the limit of a 3 sigma rule |
| 68-95-99.7 | ch8#s1, #s4 (2D) | out, link | same |
| safety margin from a data sheet, tail times number of points | nowhere (dwa has the stopping distance, not the sensor's share) | in | first use of sigma outside a filter; chapter 11's lidar |
| averaging, sqrt N, bias, calibration | ch8#s1 and ch1 (16 readings), ch7 zero point | shortened: starts from the page's rule, goes on to time and to errors that readings share | the page never says that the rule needs independence |
| fold: variance of a sum with covariance, odometry error per metre | ch8#s1 adds variances of independent errors | shortened into averaging (shared part + own part) | one example is enough |
| covariance and correlation from a table | ch8#s3 defines P and its off-diagonal cells, never computes one | in | the main gap |
| GPS in a street, wheels on a wet floor | nowhere | out | the street needs a paper on GNSS that the chapter does not need; NavSatFix goes to the kalman-filter part |
| covariance matrix, variance along a direction, eigenvectors, ellipse | ch8#s4: axes are roots of eigenvalues, 2 sigma ellipse 86.5 % | shortened: why the eigenvalue is the variance along the axis, 1 sigma ellipse 39 %, what RViz draws | the page states it, the lesson shows it |
| what one error says about the other (not in the lesson) | ch8#s3 has the gain formula with the off-diagonal cell | in, short, own | joins the table to the Kalman gain with numbers |
| NavSatFix covariance type | nowhere | left to kalman-filter (robot_localization) | belongs to configuring a filter |
| conditional probability and Bayes with whole numbers | ch8#s1 one sentence; ch11#s12 derives log odds | in | the main gap |
| repeated measurement | ch11#s12 adds log odds | in, shortened, with odds (factor 18) and a link | shows prior becoming posterior; own example of a poster for readings that are not independent |
| Bayes filter, particle filter, AMCL | ch8#s4 (8.6), ch11 | two sentences and links | written elsewhere |
| fold: product of two normal distributions | ch8#s1 | out | same formula, the page derives it |
| expected value (two ways to grasp) | lesson:bandit-mdp#estimate; ch8#s3, #s5 use E[...] without a word | one sentence with link in covariance | |
| sampling: uniform number, mu + sigma epsilon | lesson:vae#reparam; ch8 calls rng.normal and multivariate_normal | shortened: a pair of values with a given covariance through Cholesky | the page uses np.linalg.cholesky for sigma points; one program checks table, ellipse and percentages |
| quiz | | two questions written on the new parts | |

## derivatives

| part of the lesson | what the site says already | in / shortened / out | reason |
| --- | --- | --- | --- |
| rate of change, table, tangent, limit | detgrad, lesson:linear-regression#gradient | out | known; the reader has used difference quotients since chapter 3 |
| jerk | ch13 19차시 only names it (check stage); lesson:trajectory-generation of ch13 explains it | out | |
| encoder steps, 10/100/1000 Hz | ch12#s15-7b: one step at 100 Hz, 0.15 rad/s | shortened: starts there; period table, average of 20 = longer interval, delay | the servo of chapter 7 (4096 steps) in place of the lesson's XM430 (same 4096) |
| low-pass filter | ch8#s2, ch12#s15-7b | out, link | |
| forward and central difference, order of the error | ch8#s4 (8.5), day2#s35 | link | |
| choice of the step for noisy data | ch8#s4 has rounding only; ch8#s3 has one number, 1.406 m/s | in, own numbers on the page's data (cv_data) | noise against lag, best interval, compared with the page's Kalman filter |
| integration, gyro drift, sqrt n | ch8#s1 (b01) has both with numbers; ch2 | shortened to one table row | same |
| what differentiation and integration do to noise and to a bias | nowhere in one place | in, short | |
| accelerometer integrated twice (from the lesson kalman-filter) | nowhere | in, with the tilt error of this chapter (own) | explains why an IMU gives no position; the next lesson builds on it |
| rules, chain rule, gradient, descent | detgrad#s3, #s5, #s6; lesson:linear-regression, lesson:autograd | out | |
| Jacobian, joint torque, singularity, linearization | day2#s35, #s37; lesson:impedance-control; ch8#s4 | out | |
| quiz | | two questions on the new parts | |

## kalman-filter (for the next writer)

| part of the lesson | what the site says already | in / shortened / out | reason |
| --- | --- | --- | --- |
| value with uncertainty, predict and update, gain table, Q and R, steady gain, matrix equations | ch8#s2, #s3 | out | page is better |
| Apollo, Kalman 1960 | nowhere | out | history, nothing depends on it |
| misconception: averages noise away; goes on when GPS stops | ch8#s2 (average), ch8#s5 (fewer landmarks) | in: a sensor that is off, and one that lies (constant wrong value, frozen, too small R) | own runs on the page's position-velocity filter |
| EKF, UKF | ch8#s4 | out | page is better |
| robot_localization: node, 15 values, odom and map filter | ch8#s4 names the package; lesson:transforms#odom and lesson:driving-stack have the frames | in | main gap |
| double integration of an IMU | goes into derivatives#integral | link | |
| configuration (covariances, two_d_mode, velocities, REP-103, gating) | ch8#s5 gating by NIS | in, checked at the code | main gap; differential, relative and NavSatFix covariance_type belong here |
| quiz | | 1 to 2 questions | |

Order on the page: probability, derivatives, kalman-filter (each uses the one before).
