# RB-Kairos ROS bridge

On the real line the Kairos pose and UR arm joints do not go through OPC UA: each robot publishes them from ROS
straight to Kafka (`ice_data_rbkairos_<a|b>_pose`, `ice_data_rbkairos_<a|b>_arm`). The Frost model of the Kairos
only runs missions, so `ros_bridge.py` makes up the pose and the arm from them, in the line's format:
during a mission the robot goes to where that mission ended in a recorded run (along the path the students
write in `posizione()` of `studenti/comanda.py`, or in a straight line), and the arm replays
the motion recorded for it. Used by `../ice-frost-ext/src/motore/KafkaBridge.lf`.

| File | What |
|---|---|
| `ros_bridge.py` | `Kairos`: `feed()` the mission variables, `tick()` returns the Kafka messages |
| `kairos_waypoints.json` | pose [x, y, heading] at the end of each mission (`initial`: at start); in the container `percorsi` too: the students' paths, written by `studenti/motore/avvia_comanda.py` |
| `kairos_arm_trajectories.json` | recorded arm motion per robot and mission |

    python3 ros_bridge/ros_bridge.py        # self-check
