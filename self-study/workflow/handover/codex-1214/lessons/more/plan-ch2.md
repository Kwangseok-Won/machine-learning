# Plan for ch2 「더 알아보기」 (lessons vectors-matrices, transforms)

Page = SP/robotics/intro/ch2.html. Its class deck = basics1 p.42-68, manuscript chapter 2 (2.1-2.12). Conventions of the page and of day2/ch6/ch11: T_A_B turns coordinates of B into coordinates of A, inner names meet, rightmost factor first; counter-clockwise positive; quaternion [w, x, y, z] (MuJoCo), SciPy default [x, y, z, w]; rpy = Rz(yaw) Ry(pitch) Rx(roll); robot x forward, y left, z up; optical x right, y down, z forward.

## vectors-matrices

| Part of the lesson | What the site says | In? | Reason |
| --- | --- | --- | --- |
| intro (lidar turned 30 degrees) | ch2 #cup turns a cup into the robot's frame with a formula, not with columns | in, shortened | it is the example of the matrix part |
| vector (list of numbers, dimension) | linalg #s1: arrow and list; the page uses vectors from its first lines | out, two sentences and a link | known |
| addition, scalar, norm, unit vector | linalg #s1, #s7, symbols #s1 give them as definitions; none has a robot going to a goal; "unit vector" is used by ch2, day2, ch9 and explained nowhere in small steps | in, shortened: one part (goal distance, unit vector, velocity, next position) | the class's next chapters (velocity commands, ch3 IK step, ch12) use exactly these four lines |
| dot product (component along a direction, slope) | linalg #s6: two faces, projection | in, shortened: only the slope with a 10 kg robot, the sign table | linalg has the geometry, not the use; ch7 (torque) and quaternion/slerp need the sign |
| cosine similarity | roadmap clip.md (ch19) | out, no mention | explained there |
| matrix times vector by rows and by columns | linalg #s5: columns are the images of the basis (one example) ; ch2 #rotation-order: "columns hold the new axes" in one sentence | in | the missing step between the page's formula and its matrices |
| pixel scale matrix, layer of a network | ch9 #s6 (pixel), nn/perceptron | out | other pages |
| matrix times matrix, order | ch2 #rotation-order: 3D order in words; #transform: names meet | in, shortened: DR and RD by columns, (AB)C = A(BC) | how a product is computed stands nowhere on the robot pages |
| turntable and conveyor | - | out | the same comparison comes in transforms (order-compare) with frames |
| index and sigma notation | midterm/notebooks; linalg | out | not needed for the chapter |
| shape and transpose | roadmap pytorch-mlp (shapes of batches); page uses R^T without saying what T is | in, shortened, inside the product part | R^T is used by the page |
| linear equations, inverse, calibration with two markers | page: R^-1 = R^T; linalg #s5 one sentence; linear-regression lesson (more equations than unknowns) | in, shortened | inverse as "undo" and why two equal measurements give nothing; ch7 (servo calibration), ch9 (camera) come next |
| 2x2 inverse formula | nowhere on robot pages (detgrad has the determinant) | out (check stage: the writer left it out in the end) | the part solves the two equations by subtracting; no other part of the chapter uses the formula |
| singular matrix, determinant, area | detgrad #s1, rank #s8-5 | out, link | explained better and with widgets |
| two close markers | symbols #s4 (condition number in words) | in | small-number example of ill conditioning, also for hand-eye calibration (ch9) |
| straight arm, Jacobian | day2 #s37 with widget, linalg #s12 | out, link | explained better there |
| cost of products, LAPACK | detgrad #s1-4 (elimination) | out except one sentence on numpy.linalg.solve | |
| key questions | - | out; 1-2 questions for 스스로 확인 | |

## transforms

| Part | What the site says | In? | Reason |
| --- | --- | --- | --- |
| intro (camera on the wrist, tf2) | ch2 #transform (camera to room), ch6 #s27 (camera on the wrist, tf2) | out | |
| frame and pose | ch2 #s4 | shortened to the notation p_a, R_ab, p_ab | page has pose; the notation is needed below |
| 2D rotation matrix, unit circle | page uses R(-theta) and the finished formulas for the cup | in | derivation missing on the page; class deck p.45-46 has it |
| radian, values of cos and sin | page uses rad | in, fold | beginner |
| two readings (turn a point, change the frame) + translation | not on the page; ch11 #s11-1d has the 2D formula | in | the most frequent mistake (which way) |
| homogeneous transform | ch2 #transform (4x4, what is where, 1 and 0) ; ch11 #s11-1d (3x3) | in, shortened: one 3x3 example by hand | page gives no number |
| 3D example in a fold | ch2 #transform camera | out | |
| composition with three frames | ch2 #transform, day2 #s32 | out, one sentence | |
| multiply on the right or on the left | nowhere (ch11 compose_pose uses the right side without saying why) | in | needed for odometry, increments of the gyroscope, rpy fixed axes |
| inverse | ch6 #s27 derives it for the wrist; ch11 one line; class deck p.60 | in, shortened, with the page's own cup as second example | ties the page's R(-theta) to it |
| Rx, Ry, Rz, right hand | page: only in words; class deck p.44, 47 | in | matrices never written out on the page |
| optical frame | ch9 #s6 (R_BODY_OPTICAL column by column), class deck p.48; page only says "camera" | in, shortened, link to ch9 | the page's camera chain cannot be recomputed without it |
| order of 3D rotations | ch2 #rotation-order | out | |
| SO(3), determinant +1 | detgrad #s1-1 | one sentence, link | |
| roll-pitch-yaw | ch2 #rotation-order (order, gimbal lock with numbers); ch6 #s24 (rpy of URDF, fixed and moving axes) | in, shortened: why three numbers, why roll and yaw coincide | page states the lock without the reason |
| axis-angle | ch2 #quaternion one sentence (rotation vector); day2 #s33 Rodrigues | in | how the axis of a matrix is found |
| quaternion: definition, order, q = -q | ch2 #quaternion | one sentence, link | |
| why half the angle, product, turning a vector, normalising | class deck p.57-58 only | in | |
| tf2 rejects a quaternion with a wrong length | nowhere | in | met in ROS 2 (ch5, ch6) |
| why matrices cannot be averaged; slerp formula | ch2 #quaternion (class numbers); ch6 #s27 (formula, tf2 between two times) | in, shortened | |
| camera on the gripper | ch6 #s27 (same chain, with tf2), ch9 #s8 | out, link | |
| odom, base_link, map -> odom | ch11 #s13-7 (formula, REP 105), midterm-like question without rotation | in, shortened: planar pose as quaternion, one example with 90 degrees | expected by the brief; the example with rotation is new |
| arc, twist, exponential map | ch11 #s11-2b (three ways compared), materials #a-ece | out, link | |
