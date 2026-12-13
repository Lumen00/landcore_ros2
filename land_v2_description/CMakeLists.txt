cmake_minimum_required(VERSION 3.8)
project(land_v2_description)

find_package(ament_cmake REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)

# Your hardware interface + PCA9685 driver, compiled as one shared library
add_library(mecanum_system_hardware_v2 SHARED
  src/mecanum_system_hardware.cpp
  src/motorhat_driver.cpp
  src/timer.cpp
)

target_include_directories(mecanum_system_hardware_v2 PRIVATE
  include
)

ament_target_dependencies(mecanum_system_hardware_v2
  hardware_interface
  pluginlib
  rclcpp
  rclcpp_lifecycle
)

# lgpio isn't an ament package — link it directly
target_link_libraries(mecanum_system_hardware_v2 lgpio)

# Register the plugin so pluginlib/controller_manager can find it by name
pluginlib_export_plugin_description_file(hardware_interface mecanum_hardware_plugin.xml)


install(
  TARGETS mecanum_system_hardware_v2
  DESTINATION lib 
)

# Install package data
install(DIRECTORY urdf meshes launch rviz config world src include
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
