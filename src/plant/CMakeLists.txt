cmake_minimum_required(VERSION 3.10)
project(plant)


find_package(ament_cmake REQUIRED)

# -----------------------------------------------------------------------
# Install all data files (worlds, models, config, launch).
# These are pure data — no compilation needed.
# -----------------------------------------------------------------------
install(DIRECTORY
  worlds
  models
  config
  launch
  urdf
  rviz
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/takeoff.py
  scripts/odom_to_tf.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()