# Plan: 「더 알아보기」 of ch12 from pid-control (read: page pid.html to its end, lesson README and quiz to their ends)

| part of the lesson | what the site says already | in / shortened / out | reason |
| --- | --- | --- | --- |
| intro animation and hook (30° arm) | ch12 head and s14-goal: the arm stops short, droop | out | same start |
| one step at a time: force, speed, position; hold | ch12#s14-1b: zero-order hold, control period; ch4 15차시: semi-implicit Euler | out | the cart is a simpler example of what the page has measured on its pendulum |
| fold: explicit against semi-implicit Euler, energy | ch4 15차시 derives and measures it | out | belongs to ch4 |
| feedback loop | ch12#s14-servo, #s14-1 | out | same |
| P term, endless swing | ch12#s14-2, #s14-2b (with the half-period delay, which the lesson lacks) | out | page is better |
| D term, critical damping, kick, noise, filter | ch12#s14-3, #s15-7, #s15-7b | out | page is better |
| load four times as heavy: K_d doubles | ch12#s14-3 has the formula, #s15-12 runs an unknown load | out | one substitution |
| period and gain, k_d dt / m | ch12#s14-5 | shortened: one table with stiff gains at 30 Hz, inside "below a policy" | the page has the rule; what 30 Hz does to a stiff joint is new and is the reason for two loops |
| the period must be even (timer or measured dt) | nowhere (searched 들쭉날쭉, 지터 in ch4, ch5, ch7, ch12, lessons); ch12#s14-5b treats another fixed period | in, short | a Python loop and a ROS 2 node both meet it |
| I term, steady-state error, windup | ch12#s14-4, #s14-6 | out | page is better |
| K_i changed while running | ch12#s14-6 says PracticalPID stores k_i times the integral, for another reason | in, short | tuning a running joint is what the reader does next; shows up with the page's two classes |
| joint, gravity torque, equation of motion | ch12#s14-intro, #s14-3 | out | same pendulum |
| gravity feedforward, wrong model | ch12#s15-9, #s15-9b | out | page is better |
| step target, constant-speed target, minimum jerk | ch15 classical-pick#path (what it is, formula, numbers), ch13#s19-3 trapezoid, ch12#s15-try task 1 (ramp) | shortened: one paragraph and one figure, link to the formula | the curve is explained there; what a controller does with it is not |
| full feedforward (velocity, acceleration), table | ch12#s15-7 says measured D throws k_d r' away and that one fills it in, without showing it; ch15 impedance-control#computed-torque does it for two joints | in | the page's open end; done on the page's pendulum, one joint, three terms one by one |
| minimum-jerk formula fold | ch15 classical-pick#path | out, only speed and acceleration peaks (1.875, 5.77) are named | link |
| policy above, PID below; rates | pi0#two-systems (three rates), sim2real-locomotion#policy (why an angle and no torque), real-robot#loop, #servo | shortened: one paragraph with links | new is only what the inner loop makes of targets that arrive as stairs |
| stairs every 33 ms, joined smoothly | real-robot mentions a middle command; nowhere shown | in | run: kick per stair, P jump, line between the targets |
| control loop figure | ch12 has no such picture | out (looked at) | repeats the text of the part in English-size boxes; own figures show the numbers |
| SO-101, STS3215, gains in the servo | ch12#s14-servo, real-robot#servo | out, link | same |
| core questions, quiz | quizzes of ch12 | three new questions on the new parts | the rest asks what the page asks |

Order on the page: running loop (period, gain change; joins 14차시), moving target (15차시), below a policy (18장, 20장), questions, reading.
Example of all parts: the page's pendulum (J 0.2515, 4.9295 sin, damping 0.02), not the lesson's cart.
