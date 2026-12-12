cmake_minimum_required(VERSION 3.8)
project(land_v2_description)

find_package(ament_cmake REQUIRED)

# Install package data
install(DIRECTORY urdf meshes launch rviz config world src include
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
