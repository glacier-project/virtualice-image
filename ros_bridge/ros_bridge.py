"""The RB-Kairos robots for ICE Teach: pose and arm joints, as each robot publishes them from ROS on the real line.

The Frost Kairos model only says which mission is running (Control_Busy, Ongoing_Mission_Name). During a mission:
  - the robot goes to where that mission ended in a recorded run (kairos_waypoints.json): along the students'
    path for that trip if there is one (kairos_waypoints.json "percorsi", from posizione() in
    studenti/comanda.py), else in a straight line;
  - the arm replays the motion recorded for that mission (kairos_arm_trajectories.json);
both stretched to the mission's duration. Like ROS, it publishes what changed, plus everything every 5 s (for an
ICE Teach started late).

    k = Kairos("a", waypoints["kairos_a"], arm["kairos_a"], durations, waypoints.get("percorsi", {}).get("kairos_a"))
    k.feed(variable, value, now)       # every update of the robot's mission variables
    k.tick(now, ts)                    # often (every 20 ms): the Kafka (topic, line) pairs to publish now

    python3 ros_bridge/ros_bridge.py   # self-check
"""
import bisect
import collections
import math

JOINTS = ("shoulder_pan", "shoulder_lift", "elbow", "wrist_1", "wrist_2", "wrist_3")   # order of the recordings
POSE_EVERY, ARM_EVERY, ALL_EVERY = 0.5, 0.2, 5.0   # seconds


def pose_line(robot, x, y, heading, ts):
    """(topic, line) of the robot pose, as on the real line (position.z is the heading)."""
    return (f"ice_data_rbkairos_{robot}_pose",
            f"RBKairos,category=robot_pose,robot={robot},topic=/robot/robot_local_control/LocalizationComponent/world_frame/pose "
            f'frame_id="world",position.x={float(x)},position.y={float(y)},position.z={float(heading)} {ts}')


def joint_line(robot, joint, position, velocity, ts):
    """(topic, line) of one arm joint, as on the real line (no effort: a simulated arm has no torques)."""
    return (f"ice_data_rbkairos_{robot}_arm",
            f"RBKairos,category=joint_state,joint=robot_arm_{joint}_joint,part=arm,robot={robot},topic=/robot/arm/joint_states "
            f"position={float(position)},velocity={float(velocity)} {ts}")


def angle(a):
    """The same angle in [-pi, pi)."""
    return (a + math.pi) % (2 * math.pi) - math.pi


def path_key(point):
    """A place in the keys of the students' paths: "x,y" to the centimetre."""
    return f"{point[0]:.2f},{point[1]:.2f}"


def along(path, f):
    """The point a fraction f along a path given as points at equal fractions [[x, y], ...] (f=0 the first)."""
    i = min(int(f * (len(path) - 1)), len(path) - 2)
    a = f * (len(path) - 1) - i
    (xa, ya), (xb, yb) = path[i], path[i + 1]
    return xa + a * (xb - xa), ya + a * (yb - ya)


def pose_between(start, end, f, path=None):
    """The pose a fraction f of the way from start to end ([x, y, heading]): along path if given, else in a
    straight line; the heading turns the short way, evenly."""
    turn = angle(end[2] - start[2])
    if path:
        x, y = along(path, f)
    else:
        x, y = start[0] + f * (end[0] - start[0]), start[1] + f * (end[1] - start[1])
    return [x, y, angle(start[2] + f * turn)]


def arm_at(trajectory, f, duration):
    """(joints, velocities) a fraction f through a recorded arm trajectory [[f, q1..q6], ...] played in `duration` s."""
    fs = [p[0] for p in trajectory]
    i = min(max(1, bisect.bisect_left(fs, f)), len(fs) - 1)
    (fa, *qa), (fb, *qb) = trajectory[i - 1], trajectory[i]
    a = (f - fa) / (fb - fa) if fb > fa else 1.0
    dt = (fb - fa) * duration
    return [x + a * (y - x) for x, y in zip(qa, qb)], [(y - x) / dt if dt > 0 else 0.0 for x, y in zip(qa, qb)]


class Kairos:
    def __init__(self, robot, waypoints, arm, durations, paths=None, default_duration=10.0):
        self.robot = robot                        # "a" / "b"
        self.waypoints = waypoints                # mission -> pose at its end; "initial": before the first mission
        self.recorded = arm.get("missions", {})   # mission -> one arm trajectory per occurrence
        self.durations = durations                # mission -> seconds, or [seconds of each occurrence]
        self.paths = paths or {}                  # "x,y|x,y" (from|to) -> the students' path, points
        self.default_duration = default_duration
        self.pose = list(waypoints.get("initial", [0.0, 0.0, 0.0]))
        self.joints = list(arm.get("rest", [0.0] * 6))
        self.velocities = [0.0] * 6
        self.runs = collections.Counter()         # mission -> times started
        self.busy, self.name = False, ""
        self.busy_since = None                    # busy, mission not started yet (its name may come in the same update)
        self.mission = None                       # (start pose, end pose or None, arm trajectory or None, t0, duration,
                                                  #  path or None)
        self.sent = {}                            # joint -> (position, velocity) last published
        self.pose_now = self.arm_now = True       # publish at the next tick, whatever the time
        self.next_pose = self.next_arm = self.next_all = 0.0

    def feed(self, variable, value, now):
        if variable == "Ongoing_Mission_Name":
            self.name = str(value or "")
        elif variable == "Control_Busy" and bool(value) != self.busy:
            self.busy = bool(value)
            if self.busy:
                self.busy_since = now
            else:
                if self.busy_since is not None:   # a mission shorter than a tick
                    self.start()
                self.end()

    def start(self):
        n = self.runs[self.name]
        self.runs[self.name] += 1
        d = self.durations.get(self.name, self.default_duration)
        d = float(d[min(n, len(d) - 1)] if isinstance(d, list) else d)
        runs = self.recorded.get(self.name)
        arm = runs[min(n, len(runs) - 1)] if runs and d > 0 else None   # ran more often than recorded: the last one
        end = self.waypoints.get(self.name)
        path = self.paths.get(f"{path_key(self.pose)}|{path_key(end)}") if end else None
        self.mission = (list(self.pose), end, arm, self.busy_since, d, path)
        self.busy_since = None

    def end(self):
        if self.mission:
            _, end, arm, _, _, _ = self.mission
            if end:
                self.pose = list(end)
            if arm:
                self.joints = list(arm[-1][1:])
        self.velocities = [0.0] * 6
        self.mission = None
        self.pose_now = self.arm_now = True

    def tick(self, now, ts):
        if self.busy_since is not None:
            self.start()
        end = arm = None
        if self.mission:
            start, end, arm, t0, d, path = self.mission
            f = min(1.0, (now - t0) / d) if d > 0 else 1.0
            if end:
                self.pose = pose_between(start, end, f, path)

        out = []
        everything = now >= self.next_all
        if everything:
            self.next_all = now + ALL_EVERY
            self.sent.clear()
        if everything or self.pose_now or (end and now >= self.next_pose):
            out.append(pose_line(self.robot, *self.pose, ts))
            self.next_pose, self.pose_now = now + POSE_EVERY, False
        if everything or self.arm_now or (arm and now >= self.next_arm):
            if arm:
                self.joints, self.velocities = arm_at(arm, max(0.0, f), d)
            for joint, q, v in zip(JOINTS, self.joints, self.velocities):
                last = self.sent.get(joint)
                if last is None or abs(last[0] - q) > 1e-3 or (last[1] == 0) != (v == 0):   # changed
                    out.append(joint_line(self.robot, joint, q, v, ts))
                    self.sent[joint] = (q, v)
            self.next_arm, self.arm_now = now + ARM_EVERY, False
        return out


if __name__ == "__main__":
    import json
    import os

    p = pose_between([0, 0, 3.0], [2, 4, -3.0], 0.5)
    assert p[:2] == [1.0, 2.0] and abs(abs(p[2]) - math.pi) < 0.01, p   # across +-pi, not through 0
    assert pose_line("a", 1, 2.5, -0.5, 7)[1].endswith('position.x=1.0,position.y=2.5,position.z=-0.5 7')
    assert joint_line("b", "wrist_1", 0.1, 0, 8) == ("ice_data_rbkairos_b_arm", "RBKairos,category=joint_state,joint=robot_arm_wrist_1_joint,"
                                                    "part=arm,robot=b,topic=/robot/arm/joint_states position=0.1,velocity=0.0 8")

    # arm trajectory recorded at any speed, stretched to 20 s: 1 rad in 10 s
    q, v = arm_at([[0.0] + [0.0] * 6, [0.5] + [1.0] * 6, [1.0] + [0.0] * 6], 0.25, 20.0)
    assert abs(q[0] - 0.5) < 1e-9 and abs(v[0] - 0.1) < 1e-9, (q, v)

    # a mission: busy rises before the name in the same update; the second occurrence lasts 20 s
    k = Kairos("a", {"initial": [0, 0, 0], "go": [2, 0, 0]}, {"missions": {"go": [[[0.0] + [0.0] * 6, [1.0] + [1.0] * 6]]}},
               {"go": [10, 20]}, default_duration=5.0)
    assert k.tick(0.0, 0)[0][0] == "ice_data_rbkairos_a_pose"
    k.feed("Control_Busy", True, 1.0)
    k.feed("Ongoing_Mission_Name", "go", 1.0)
    k.tick(6.0, 0)
    assert abs(k.pose[0] - 1.0) < 1e-9 and abs(k.joints[0] - 0.5) < 1e-9, (k.pose, k.joints)   # half way through 10 s
    k.feed("Control_Busy", False, 11.0)
    assert k.pose == [2, 0, 0] and k.joints[0] == 1.0 and k.velocities == [0.0] * 6
    k.feed("Control_Busy", True, 12.0)
    k.tick(12.0, 0)
    assert k.mission[4] == 20

    # a students' path: a bend through (1, 1) on the way from (0, 0) to (2, 0)
    assert along([[0, 0], [1, 1], [2, 0]], 0.25) == (0.5, 0.5) and along([[0, 0], [1, 1], [2, 0]], 1.0) == (2, 0)
    k = Kairos("a", {"initial": [0, 0, 0], "go": [2, 0, 0]}, {"missions": {}}, {"go": 10},
               paths={"0.00,0.00|2.00,0.00": [[0, 0], [1, 1], [2, 0]]})
    k.feed("Control_Busy", True, 0.0)
    k.feed("Ongoing_Mission_Name", "go", 0.0)
    k.tick(5.0, 0)
    assert k.pose[:2] == [1.0, 1.0], k.pose   # half way: on the bend, not on the straight line
    k.feed("Control_Busy", False, 10.0)
    assert k.pose == [2, 0, 0]

    # the recorded data: every trajectory goes from 0 to 1, the missions of the recipe are there
    here = os.path.dirname(os.path.abspath(__file__))
    arm = json.load(open(os.path.join(here, "kairos_arm_trajectories.json")))
    for robot in ("kairos_a", "kairos_b"):
        for mission, runs in arm[robot]["missions"].items():
            for run in runs:
                assert run[0][0] == 0.0 and run[-1][0] == 1.0 and all(len(p) == 7 for p in run), (robot, mission)
                assert all(a[0] < b[0] for a, b in zip(run, run[1:])), (robot, mission)
    assert {"pickCovertopFromWarehouse", "placeBoardToPallet", "home"} <= arm["kairos_a"]["missions"].keys()
    print("ROS BRIDGE OK")
