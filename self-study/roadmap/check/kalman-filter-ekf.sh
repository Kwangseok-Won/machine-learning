#!/bin/bash
# The Ekf class of robot_localization 3.11.0 (the release for ROS 2 Lyrical), compiled without ROS and driven in a straight line.
#   bash check/kalman-filter-ekf.sh <empty scratch folder> > check/kalman-filter-ekf.txt
# Needs git, curl and g++. Three small stand-ins replace rclcpp::Time, angles and std_msgs; ekf.cpp and filter_base.cpp are unchanged.
set -e
cd "$1"
git clone -q --depth 1 --branch 3.11.0 https://github.com/cra-ros-pkg/robot_localization rl
curl -sSL https://gitlab.com/libeigen/eigen/-/archive/3.4.0/eigen-3.4.0.tar.gz | tar xz
mkdir -p stub/rclcpp stub/angles stub/std_msgs/msg
cat > stub/rclcpp/time.hpp <<'END'
#pragma once
// Minimal stand-in for rclcpp::Time and rclcpp::Duration, enough for ekf.cpp and filter_base.cpp
#include <cstdint>
#include <string>
#include <iomanip>
typedef int64_t rcl_time_point_value_t;
enum rcl_clock_type_t { RCL_ROS_TIME };
namespace rclcpp {
class Duration { int64_t n_; public:
  Duration(int32_t s, uint32_t ns): n_(int64_t(s)*1000000000+ns) {}
  struct R{}; Duration(int64_t n, R): n_(n) {}
  static Duration from_seconds(double s) { return Duration(int64_t(s*1e9+(s<0?-.5:.5)), R{}); }
  static Duration raw(int64_t n) { return Duration(n, R{}); }
  int64_t nanoseconds() const { return n_; } double seconds() const { return n_*1e-9; }
  bool operator>(const Duration&o) const { return n_>o.n_; } bool operator>=(const Duration&o) const { return n_>=o.n_; } };
class Time { int64_t n_; public:
  Time(int64_t s=0, uint32_t ns=0, rcl_clock_type_t=RCL_ROS_TIME): n_(s*1000000000+ns) {}
  static Time at(double s) { Time t; t.n_=int64_t(s*1e9+.5); return t; }
  int64_t nanoseconds() const { return n_; } double seconds() const { return n_*1e-9; }
  bool operator>(const Time&o) const { return n_>o.n_; } bool operator>=(const Time&o) const { return n_>=o.n_; }
  Duration operator-(const Time&o) const { return Duration::raw(n_-o.n_); } };
}
END
cat > stub/angles/angles.h <<'END'
#pragma once
#include <cmath>
namespace angles { inline double normalize_angle(double a){ double r=std::fmod(a+M_PI,2*M_PI); if(r<=0) r+=2*M_PI; return r-M_PI; } }
END
cat > stub/std_msgs/msg/header.hpp <<'END'
#pragma once
namespace std_msgs { namespace msg { struct Header { struct S { int sec; unsigned nanosec; }; typedef S _stamp_type; }; } }
END
cat > run_ekf.cpp <<'END'
// args: seconds, messages per second, two_d_mode, mask (vx, vy, wheel yaw rate, gyro yaw rate), factor on Q, silent from (s)
#include "robot_localization/ekf.hpp"
#include "robot_localization/filter_common.hpp"
#include <cstdio>
#include <cstdlib>
using namespace robot_localization;
static Measurement meas(double t, bool two_d){ Measurement m; m.time_=rclcpp::Time::at(t); m.update_vector_.assign(15,false); m.measurement_=Eigen::VectorXd::Zero(15); m.covariance_=Eigen::MatrixXd::Zero(15,15);
  if(two_d) for(int i: {2,3,4,8,9,10,14}){ m.update_vector_[i]=true; m.covariance_(i,i)=1e-6; } return m; }
int main(int c,char**a){ double secs=atof(a[1]), dt=1/atof(a[2]); bool two=atoi(a[3]); const char*mask=a[4]; double qs=c>5?atof(a[5]):1; double stop=c>6?atof(a[6]):1e9; double yaw=0;
  Ekf f; Eigen::MatrixXd Q=f.getProcessNoiseCovariance()*qs; f.setProcessNoiseCovariance(Q);
  int n=int(secs/dt+.5);
  if(c>7){ // turning: the gyro says 0.5 rad/s in every message, the wheels 0.6 rad/s in every a[7]-th one with the variance a[8]
    int steps=atoi(a[7]); double variance=atof(a[8]);
    for(int k=0;k<=n;k++){ double t=1+k*dt;
      auto g=meas(t,two); g.update_vector_[11]=true;g.measurement_(11)=.5;g.covariance_(11,11)=.0001; f.processMeasurement(g);
      if(k&&k%steps==0){auto w=meas(t,two); w.update_vector_[11]=true;w.measurement_(11)=.6;w.covariance_(11,11)=variance; f.processMeasurement(w);} }
    printf("yaw %.4f\n",f.getState()(5)); return 0; }
  for(int k=0;k<=n;k++){ double t=1+k*dt;
    if(k*dt>=stop+1e-6&&mask[3]!='1'){ f.predict(rclcpp::Time::at(t),rclcpp::Duration::from_seconds(dt)); continue; }
    if(k*dt<=stop+1e-6){
    auto m=meas(t,two); if(mask[0]=='1'){m.update_vector_[6]=true;m.measurement_(6)=.5;m.covariance_(6,6)=.0025;}
    if(mask[1]=='1'){m.update_vector_[7]=true;m.covariance_(7,7)=.0025;}
    if(mask[2]=='1'){m.update_vector_[11]=true;m.measurement_(11)=yaw;m.covariance_(11,11)=.01;}
    f.processMeasurement(m);}
    if(mask[3]=='1'){auto i=meas(t,two); i.update_vector_[11]=true;i.measurement_(11)=yaw;i.covariance_(11,11)=.0001; f.processMeasurement(i);} }
  auto P=f.getEstimateErrorCovariance(); auto s=f.getState();
  printf("sigma x %.4f y %.4f z %.4f roll %.4f yaw %.4f vx %.4f vy %.4f vyaw %.4f | x %.4f y %.4f yaw %.4f vx %.4f\n",sqrt(P(0,0)),sqrt(P(1,1)),sqrt(P(2,2)),sqrt(P(3,3)),sqrt(P(5,5)),sqrt(P(6,6)),sqrt(P(7,7)),sqrt(P(11,11)),s(0),s(1),s(5),s(6)); }
END
g++ -std=c++17 -O2 -Istub -Irl/include -Ieigen-3.4.0 run_ekf.cpp rl/src/ekf.cpp rl/src/filter_base.cpp rl/src/filter_utilities.cpp -o run_ekf
# seconds, messages per second, two_d_mode, which of (vx, vy = 0, wheel yaw rate, gyro yaw rate), factor on Q, wheels silent from
echo "wheels: $(./run_ekf 60 10 1 1010)"
echo "sideways: $(./run_ekf 60 10 1 1110)"
echo "gyro: $(./run_ekf 60 10 1 1111)"
echo "Q / 100: $(./run_ekf 60 10 1 1111 0.01)"
echo "no two_d_mode: $(./run_ekf 60 10 0 1111)"
echo "silent: $(./run_ekf 20 10 1 1110 1 10)"
echo "silent, gyro alive: $(./run_ekf 20 10 1 1111 1 10)"
# 5 s of turning with 100 gyro messages per second: the heading (rad) with 10 or 100 wheel messages per second
echo "turning, 10 per second, variance 0.01: $(./run_ekf 5 100 1 1111 1 1e9 10 0.01)"
echo "turning, 10 per second, variance 0: $(./run_ekf 5 100 1 1111 1 1e9 10 0)"
echo "turning, 100 per second, variance 0.01: $(./run_ekf 5 100 1 1111 1 1e9 1 0.01)"
echo "turning, 100 per second, variance 0: $(./run_ekf 5 100 1 1111 1 1e9 1 0)"
