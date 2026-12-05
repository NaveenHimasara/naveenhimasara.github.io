"""Project texts. Run once to (re)write every projects/<slug>/project.json:

    python tools/content.py

After that you can edit the project.json files directly (they are the real source for build.py).
Running this file again OVERWRITES those project.json files with the texts below.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

P = []

# ---------------------------------------------------------------- ROBOTICS
P.append(dict(
    slug="humanoid-robot", order=1, featured=True, category="robotics", badge="Flagship",
    title="Bipedal Humanoid Robot", short="Humanoid Robot",
    tagline="A 12-servo walking robot, designed in SolidWorks, trained in a real-world physics simulation, and now balancing on real hardware.",
    meta={"Period": "Oct 2026 – now", "Status": "Real body built · balance tests", "Role": "Design, simulation, control, firmware"},
    stats=[{"value": "12", "label": "servo joints"}, {"value": "31/31", "label": "one-leg balance levels passed in sim"},
           {"value": "7", "label": "hard one-leg poses held"}, {"value": "20°/s", "label": "safety speed cap on real robot"}],
    flow=["SolidWorks body", "URDF export", "MuJoCo physics", "Real servo + IMU models", "Training ladders", "Phone app + ESP32 firmware", "Real robot"],
    problem="Build a low-cost two-legged robot that can stand, balance on one leg, walk and step over small obstacles, using cheap hobby servos instead of expensive robot actuators. I also wanted to prove each skill in simulation first, so the real robot is not broken while learning.",
    why="A humanoid is the hardest test of mechatronics. It needs mechanical design, electronics, sensing, control and software all working together. Hobby servos are cheap but weak and have no feedback, so the robot only works if the control is clever. That is exactly the skill I wanted to build.",
    challenge=[
        "<b>Weak, feedback-less servos.</b> MG996R and DS3218 servos have dead bands, limited speed and no position feedback, so the controller must plan within their real limits.",
        "<b>The simulator lied at first.</b> The CAD export had the servos as solid steel (robot 4.3 kg instead of ~2 kg) and a centre of mass outside the body. I found and fixed these exporter bugs.",
        "<b>Sensor truth.</b> Android's built-in tilt fusion reads a weight shift as a tilt, which makes the robot fall. The phone app now does its own gyro and accelerometer fusion.",
        "<b>Electronics effects.</b> The PCA9685 servo driver moves in 0.44–0.66° steps, which causes real shaking. I modelled it from the datasheet instead of adding fake noise.",
        "<b>Physics limits.</b> An energy calculation showed the first body could never stand up by itself (0.07 J available vs ~4 J needed). That changed the next design."
    ],
    contribution=[
        "Designed the full robot body in SolidWorks (two versions) and chose the servos, battery and electronics layout.",
        "Built the simulation pipeline: SolidWorks → URDF → MuJoCo, with mass and joint fixes.",
        "Wrote a <b>real-world simulation layer</b> that models the servos, PWM driver, Wi-Fi delay and phone IMU from their datasheets, with no made-up effects.",
        "Designed training ladders (balance levels, hard poses, walking steps) and ran unattended training with automatic checks.",
        "Wrote the ESP32 (XIAO) servo firmware with UDP control, a 200 ms watchdog and a latched emergency stop, plus an Android \"robot brain\" app.",
        "Built a live animator tool: change a joint value, press PUSH, and the real robot moves at a safe speed after a simulation safety check."
    ],
    tech="Mechanical design, rigid-body physics, control and optimisation, embedded C++, Android and networking, all in one system.",
    tech_tags=["SolidWorks", "URDF", "MuJoCo", "Python", "NumPy", "CEM optimisation", "ESP32-S3 / XIAO", "PCA9685", "PlatformIO C++", "Android (Kotlin, Compose)", "UDP over Wi-Fi", "IMU sensor fusion"],
    value=[
        "The simulation follows real hardware limits, so results learned in the simulator carry over to the real robot.",
        "Safety is designed in from the start: speed caps, emergency stop on button, Space and Enter, watchdog hold, limp-on-boot after an emergency.",
        "The same method works for any servo-driven robot: arms, legged robots, animatronics."
    ],
    result=[
        "Final body passed <b>all 31 one-leg balance levels</b> in the real-world simulation and holds 7 hard one-leg poses (plus mirrors).",
        "Slow walking passed levels W1–W6 (4 steps of 6 cm) in simulation; the earlier body stepped over 15 mm obstacles.",
        "The real robot is assembled. First balance tests run at a 20°/s speed cap with emergency stop. Real walking is the next step."
    ],
    cover="01-hard-pose-one-leg.png",
    captions={
        "01-hard-pose-one-leg.png": "Hard pose 1: standing on one leg (simulation)",
        "02-body-views.png": "Final body: front, side and 3/4 views",
        "03-all-joints.png": "Every joint tested one by one",
        "04-hard-pose-4.png": "Hard pose 4",
        "05-obstacle-tests.png": "Obstacle course: stairs, strips and bumps",
        "06-night-training-report.png": "Overnight training report (old body)",
        "07-floor-map-3d.png": "Floor height map built from the hip laser while walking",
        "pose_hard_pose_1.mp4": "Hard pose 1: learned one-leg balance",
        "ladder_level7.mp4": "Balance ladder level 7: knee out to the side",
        "walk_W6.mp4": "Walk level W6: 4 steps of 6 cm",
        "ability_now.mp4": "First body: stairs, strips and bumps",
        "joined_15mm.mp4": "First body: walking over 15 mm strips"
    }
))

P.append(dict(
    slug="stereo-depth-vision", order=6, featured=True, category="robotics",
    title="Stereo Depth Vision for the Robot", short="Stereo Depth Vision",
    tagline="Proving a 2-camera depth sensor in simulation before buying it: 3D points, a LiDAR-style map and a whole-room map built while driving.",
    meta={"Period": "Nov 2026", "Status": "Proven in simulation", "Role": "Vision pipeline and test rig"},
    stats=[{"value": "2.7%", "label": "median depth error"}, {"value": "15–19", "label": "frames per second, live"},
           {"value": "40 mm", "label": "camera baseline"}],
    flow=["Left + right camera", "Stereo matching (SGBM)", "Depth image", "3D points", "Top-down LiDAR-style map", "Walk / obstacle / drop zones"],
    problem="The robot needs to see the free path, obstacles and drops in front of it. A LiDAR is expensive. Could two cheap cameras 40 mm apart give good enough depth, and how far can they see? I wanted the answer before buying a matched camera pair.",
    why="Buying hardware first and finding out later that it cannot do the job wastes money and time. A realistic simulation answers the question for free and shows exactly what to expect.",
    challenge=[
        "Doing <b>real stereo matching</b> on rendered left/right images, not reading the simulator's hidden depth, so the result is honest.",
        "A short 40 mm baseline means depth gets noisy with distance, so I measured where the depth is still reliable (under ~2.6 m).",
        "Turning depth into robot-frame points and then into a top-down map with walkable, obstacle and drop areas.",
        "Keeping it fast enough to drive live (15–19 FPS)."
    ],
    contribution=[
        "Modelled the camera mount from my CAD drawing (40 mm baseline, ~62° field of view).",
        "Built the render → disparity → depth → point cloud → map pipeline and checked every step against the true depth.",
        "Made an interactive tool: drive the stereo head around furnished rooms, stairs and clutter, and watch the live scan and the overall room map grow.",
        "Built camera-only path following in simulation: the robot is steered only by what its camera sees."
    ],
    tech="Computer vision geometry (stereo matching, triangulation), point clouds, occupancy maps and real-time rendering.",
    tech_tags=["Python", "OpenCV (SGBM)", "MuJoCo rendering", "NumPy", "Point clouds", "Occupancy mapping"],
    value=["Shows the exact accuracy and range of a camera pair before any money is spent.",
           "Gives the robot a cheap alternative to LiDAR for obstacle and drop detection."],
    result=["<b>2.7% median depth error</b>; a shoebox measured at 0.71 m vs 0.72 m true distance.",
            "Live 15–19 FPS, with a robot-centred live scan and a whole-room map built while driving."],
    cover="01-live-stereo-map.png",
    captions={"01-live-stereo-map.png": "Live view: left camera, depth, walk/obstacle zones and maps",
              "02-real-vs-map.png": "Real room (left) vs the map stereo vision built (right)",
              "03-3d-points.png": "3D point model from stereo depth",
              "04-floor-map.png": "Floor map from a simulated walk",
              "vision_walk.mp4": "Camera-only steering along a path (simulation)"}
))

P.append(dict(
    slug="alphaflight-drone", order=19, featured=True, category="tools",
    related=[{"slug": "alphaflight-pcb", "label": "The drone board I designed for it", "text": "AlphaFlight Mini: my own ESP32-S3 drone PCB with charging, power conversion and four motor drivers. This controller software runs on it."}],
    title="AlphaFlight: ESP32 Drone Flight Controller", short="AlphaFlight Drone",
    tagline="My own drone flight controller: 1 kHz stabilisation loop, autotune, phone control over Wi-Fi, wireless firmware updates and a custom PCB.",
    meta={"Period": "Oct 2026 – now", "Status": "v3.1 · tuning and flight tests", "Role": "Firmware, control, web app, PCB"},
    stats=[{"value": "1 kHz", "label": "PID control loop"}, {"value": "6", "label": "app tabs: fly, motor, self-fly, live, setup, tune"},
           {"value": "OTA", "label": "wireless firmware upload"}],
    flow=["IMU (gyro + accel)", "Attitude estimate", "PID at 1 kHz", "Motor mixer", "4 motors", "Phone web app (WebSocket)"],
    problem="Commercial flight controllers are a black box. I wanted to build the full flight stack myself on an ESP32: sensing, stabilisation, motor mixing and a phone app to fly and tune it, without a separate radio controller.",
    why="A drone is a fast, unstable system: if the control is wrong it falls in under a second. Building it from scratch teaches real-time control, sensor noise handling and safety design in a way that a ready-made board never does.",
    challenge=[
        "<b>Gyro noise</b> made the yaw reading drift at high motor power, even when the drone was not turning.",
        "<b>Battery sag</b>: voltage dropped from 4.08 V to 2.8 V at only ~20% motor power, which pointed to a weak battery or connector.",
        "<b>Motor order and \"front\" must match</b> between the setup wizard and the mixer, or corrections go to the wrong motors. I added props-off physical checks.",
        "Mixer rule: throttle is only the average, and any one motor may go up to 100% when balance needs it."
    ],
    contribution=[
        "Wrote the flight firmware (PlatformIO, C++) with a 1 kHz PID loop, autotune and fixed-level self-fly modes (RUN, LIFTED, LAND).",
        "Built the phone web app served by the drone: dual joysticks, throttle limits, live graphs, setup wizard and live tuning.",
        "Added wireless (OTA) firmware updates and safety: STOP button, throttle rate limit (60%/s), arm/disarm and link-lost handling.",
        "Designed the <b>AlphaFlight Mini</b> PCB around the ESP32-S3 in KiCad."
    ],
    tech="Real-time embedded control, sensor filtering, PID tuning, Wi-Fi networking and PCB design.",
    tech_tags=["ESP32-S3", "PlatformIO C++", "PID control", "Autotune", "WebSocket", "HTML/JS web app", "OTA updates", "KiCad 10"],
    value=["A fully understood flight stack that can be changed for any frame, sensor or mission.",
           "Tuning values can be changed live from the phone, so tuning takes minutes instead of re-flashing."],
    result=["Firmware v3.1 with 1 kHz loop, autotune, self-fly tab and OTA is built; the custom PCB is designed.",
            "Currently in tuning and flight testing, with battery and gyro-noise fixes in progress."],
    cover="01-pilot-app.png",
    captions={"01-pilot-app.png": "Phone pilot screen (shown here with no drone connected)",
              "02-tune-tab.png": "Live tuning tab",
              "03-alphaflight-pcb.png": "AlphaFlight Mini V1.0 PCB (KiCad)"}
))

# ---------------------------------------------------------------- AI VISION
P.append(dict(
    slug="oil-detector", order=3, featured=True, category="vision", badge="Personal product",
    title="Dimension Editors Oil Detector", short="Oil Detector",
    tagline="Identifies the type of edible oil from one close-up phone photo through the bottle, with a desktop app and a private web version.",
    meta={"Period": "Nov – Dec 2026", "Status": "v2 · web version live (private)", "Role": "Data, model, apps, server"},
    stats=[{"value": "90%", "label": "accuracy (152 of 169 photos)"}, {"value": "5", "label": "oil types"},
           {"value": "0.2 s", "label": "per photo"}],
    flow=["Close-up photo", "10 image areas", "AI classifier (YOLO11s-cls)", "Vote across areas", "Oil type + confidence", "NOT SURE when unclear"],
    problem="Different edible oils (coconut, sunflower, palm-based and others) look similar, and checking them needs experience. The goal: take one close-up photo through the bottle and get the oil type in a fraction of a second.",
    why="Fast, cheap checking helps catch mix-ups and wrong labels without lab tests. It is also a good test of how far a small, well-trained vision model can go with very little data.",
    challenge=[
        "<b>Very little data</b>: version 1 had only 20 photos. The colour of the oil is the main clue, so colour-changing augmentation could not be used.",
        "<b>Confident mistakes</b>: some wrong answers came with 94–100% confidence, so a simple \"NOT SURE\" threshold was not enough on its own.",
        "Most new photos were iPhone <b>HEIC</b> files, which were silently skipped until I added a HEIC reader.",
        "Training on a 4 GB laptop GPU without running out of memory."
    ],
    contribution=[
        "Designed the data workflow: new customer photos go into an inbox, are trained on, then moved to \"trained samples\".",
        "Trained the model with a 5-round by-photo accuracy check before every release, so the reported accuracy is honest.",
        "Built the desktop app (open or drop a photo → IDENTIFY OIL → score bars) and a one-click retrain button.",
        "Built a web version on my Linux server with a login, scrypt passwords, lock-out after 5 wrong tries, and an ONNX engine (no heavy PyTorch on the server)."
    ],
    tech="Image classification with tiny datasets, honest evaluation, model export and secure web deployment.",
    tech_tags=["YOLO11s-cls", "PyTorch + CUDA", "ONNX Runtime", "PySide6", "Starlette", "Cloudflare Tunnel", "pm2", "HEIC support"],
    value=["Gives a fast first answer without lab equipment.",
           "Accuracy grows simply by adding more photos to the inbox and pressing Train."],
    result=["Version 1: 70% (20 photos). <b>Version 2: 90% (152 of 169 photos)</b> across 5 oil types.",
            "Per type: run oil 11/11, sunflower 69/73, RDB 15/17, white coconut 55/63.",
            "The web version is live on my server for invited users only."],
    cover="01-white-coconut.png",
    captions={"01-white-coconut.png": "White coconut oil identified: all 10 image areas agree",
              "02-sunflower.png": "Sunflower oil identified"}
))

P.append(dict(
    slug="bracup-inspector", order=7, featured=True, category="vision", badge="Customer project",
    title="BraCup Inspector: Defect Detection", short="BraCup Inspector",
    tagline="Finds small specks, holes and stains on heat-moulded bra cups from ordinary phone photos, for a garment manufacturer.",
    meta={"Period": "Oct – Nov 2026", "Status": "Delivered · improving", "Role": "Backend, AI model, web app"},
    stats=[{"value": "22/25", "label": "defective photos caught (rules: 15/25)"}, {"value": "0.84", "label": "AUC on new photos (rules: 0.71)"},
           {"value": "737", "label": "real photos used, no hand-labelling of all"}],
    flow=["Phone photo", "Find the cup (U²-Net)", "Spot detector", "CNN verifier", "PASS / FAIL + marked defects"],
    problem="A garment manufacturer needed to find small defects (dark specks, holes, contamination, rim stains) on heat-moulded bra cups. Their rules: only phone photos (no changes to the production line), fast enough to use, and only free tools that are safe for commercial use.",
    why="Small defects are easy for a tired human to miss and expensive when a customer finds them. A tool that marks suspect spots lets inspectors focus on the cups that matter.",
    challenge=[
        "<b>No good-cup photos for a long time</b>: 737 rejected photos and zero good ones, with no labels.",
        "Cups come in many colours (red, yellow, blue, purple, black), with printed lettering and cut edges that look like defects.",
        "Skin, watches and glare in the photos had to be removed from the cup area.",
        "Licence rule: no AGPL tools (so no YOLO). Labelling 600+ photos by hand was too slow."
    ],
    contribution=[
        "Built a noise-normalised spot detector plus a RandomForest verifier trained from labels made in the app.",
        "Built a <b>self-training</b> PyTorch CNN (ResNet18) that learns from the unlabelled photos, with a \"two judges must agree\" rule so it does not drift.",
        "Hand-labelled a separate test set of 32 new photos that is never trained on, to measure honestly.",
        "Built the FastAPI backend and web app: inspect, dataset and labels, train and evaluate, settings."
    ],
    tech="Classical image processing combined with deep learning, self-training on unlabelled data, and licence-aware tool choice.",
    tech_tags=["Python", "OpenCV", "PyTorch (ResNet18)", "ONNX", "U²-Net (Apache-2.0)", "scikit-learn", "FastAPI", "JavaScript"],
    value=["Works with the customer's existing phones, with no change to the line.",
           "Uses only free tools with commercial-safe licences."],
    result=["On new photos: the CNN catches <b>22 of 25</b> defective photos vs 15 for the rules alone (AUC 0.84 vs 0.71).",
            "About 0.75 s per 12 MP photo on a laptop CPU.",
            "Good-cup photos arrived later; false rejects on good cups already dropped from 30 to 22 of 46, and work continues."],
    cover="01-inspect.png",
    captions={"01-inspect.png": "Inspect screen: cup outline, 4 marked defects and a FAIL verdict"}
))

P.append(dict(
    slug="cfu-colony-counter", order=8, featured=False, category="vision", badge="Customer project",
    title="AlphaVision CFU: Bacteria Colony Counter", short="CFU Colony Counter",
    tagline="Counts bacteria colonies on a petri-dish photo and calculates CFU/mL or CFU/g for food-industry testing.",
    meta={"Period": "Nov 2026", "Status": "v2 working · phase 2 planned", "Role": "Data, model, maths, app"},
    stats=[{"value": "1.4%", "label": "median count error"}, {"value": "86%", "label": "plates within 10%"},
           {"value": "65", "label": "unseen real test plates"}],
    flow=["Plate photo", "Find the dish", "Tiles + AI detector", "Count + uncertain marks", "CFU maths (ISO 7218)", "Report"],
    problem="Food labs count bacteria colonies by eye, which is slow and varies between people. The customer wanted to upload a plate photo and get the colony count and CFU result, with the plating method and dish size selectable.",
    why="Counting hundreds of colonies by hand is tiring and error-prone. An automatic count with clear uncertainty marks speeds up the lab and makes results repeatable.",
    challenge=[
        "No customer photos yet, so I used a public dataset with a commercial-friendly licence (CC BY 4.0) and avoided one that is non-commercial only.",
        "Clear agar plates with small glassy colonies were missing from public data, so I generated realistic <b>synthetic plates</b>.",
        "Large plates need tiling without double-counting at tile edges.",
        "Correct lab maths: countable ranges, Poisson 95% range and the ISO 7218 weighted mean."
    ],
    contribution=["Built the synthetic plate generator and the data preparation (per-species test split never used for training).",
                  "Trained and fine-tuned the YOLO11s detector, then chose the confidence settings on a validation sweep.",
                  "Wrote the CFU maths and warnings (tilted plate, dish not fully in photo, too many to count).",
                  "Built the desktop app with click-to-correct marks and saved reports."],
    tech="Object detection, synthetic data, tiled inference and microbiology calculation standards.",
    tech_tags=["YOLO11s", "PyTorch", "OpenCV", "Synthetic data", "PySide6", "ISO 7218 / APHA rules"],
    value=["Repeatable counts in seconds, with the uncertain colonies highlighted for a person to check.",
           "Licence-aware data choices make it safe to sell."],
    result=["On 65 unseen real photos: median error <b>1.4%</b>, 86% within 10%, 98% within normal counting statistics.",
            "Phase 2 (time-lapse growth and death tracking) is planned."],
    cover="01-app-count.png",
    captions={"01-app-count.png": "App counting 124 colonies (true count 130); orange = uncertain",
              "02-550-colonies.jpg": "Dense plate: 552 counted vs 550 true",
              "03-289-colonies.jpg": "289 true vs 294 counted"},
    credits="Plate photos from Makrai et al. 2023, Scientific Data (CC BY 4.0)."
))

P.append(dict(
    slug="alphavision-counter", order=5, featured=True, category="vision",
    title="AlphaVision Parts Counter", short="AlphaVision Counter",
    tagline="Counts screws and nuts in a pile in 0.05 s. It started with precise classical measurement and ended as a trained AI on an Orange Pi.",
    meta={"Period": "Oct – Nov 2026", "Status": "Deployed on Orange Pi", "Role": "Vision, AI training, apps, deployment"},
    stats=[{"value": "5/5", "label": "real piles counted exactly"}, {"value": "0.05 s", "label": "per photo"},
           {"value": "0.31 mm", "label": "max size error (measurement version)"}],
    flow=["LED light bed", "Camera photo", "AI segmentation (whole parts)", "Remove duplicate outlines", "Count per part type"],
    problem="Counting small parts (M2 nuts, M3 screws) by hand for packing is slow and error-prone. Parts touch, overlap and pile up, and different sizes must be told apart.",
    why="Fast, exact counting saves time in stores and production. The project also taught when classical vision is enough and when a learned model is needed.",
    challenge=[
        "<b>Dense piles</b>: a pixel method cannot tell a real crossing from an extra copy. No single overlap rule worked for all photos.",
        "Gaps between packed nuts looked like holes and created fake parts (344 packed nuts were miscounted as 373 at first).",
        "Camera auto white balance and reflections changed the image between scans.",
        "There were no labelled training images."
    ],
    contribution=[
        "Built a <b>measurement counter</b> first: calibrated millimetre fingerprints, 0.31 mm max error, ~40 ms per 10 parts.",
        "Built a library-free counter on an LED backlight bed (no shadows) for bulk nuts.",
        "Then trained an instance-segmentation model on <b>synthetic piles made from real cut-out parts</b>, so no hand labelling was needed.",
        "Built two apps: <b>AlphaVision Trainer</b> (teach a new part in 4 steps) and <b>AlphaVision Counter</b>, and deployed the counter on an Orange Pi 5 Pro with ONNX."
    ],
    tech="Classical measurement vision, synthetic data generation, instance segmentation, edge deployment.",
    tech_tags=["OpenCV", "YOLO11n-seg", "PyTorch + CUDA", "ONNX", "PySide6", "Orange Pi 5 Pro", "Synthetic data"],
    value=["A new part can be taught from a few photos, with no labelling.",
           "Runs on a small edge computer next to the work bench."],
    result=["AI model: <b>5 of 5 real piles counted exactly</b> (up to 25 screws), ~0.05 s per photo, stable over a wide range of settings.",
            "Measurement version: all parts found, identical counts over repeated frames, 0.31 mm max error.",
            "Counter deployed on the Orange Pi; the Trainer stays on the laptop and shares models over the network."],
    cover="01-25-screws.jpg",
    captions={"01-25-screws.jpg": "25 screws in a pile, counted exactly (25 by eye)",
              "02-synthetic-piles.jpg": "Synthetic training piles made from real parts",
              "03-cut-out-parts.jpg": "Real parts cut out automatically for training",
              "04-boot-screen.png": "AlphaVision start screen on the Orange Pi"}
))

# ---------------------------------------------------------------- AI AGENTS
P.append(dict(
    slug="fides-ai-companion", order=2, featured=True, category="agents", badge="Flagship",
    title="FIDES: Personal AI Companion", short="FIDES AI Companion",
    tagline="A voice AI assistant that knows me, talks naturally, controls my laptop, sees through cameras when asked, and runs 24/7 on a Raspberry Pi.",
    meta={"Period": "Oct 2026 – now", "Status": "In daily use", "Role": "Architecture, voice, tools, apps"},
    stats=[{"value": "1.2 s", "label": "to first spoken words (was 4 s)"}, {"value": "~300", "label": "new tokens per reply (was 17,000)"},
           {"value": "24/7", "label": "core running on a Raspberry Pi"}],
    flow=["Wake word / hotkey / phone app", "Speech to text (Whisper)", "AI brain + tools", "Actions: apps, camera, reminders", "Natural voice (Kokoro)"],
    problem="Normal voice assistants are generic: they forget you, cannot use your own computer and devices, and the good ones need paid APIs. I wanted a personal assistant that remembers me, speaks naturally, can act on my laptop and home devices, and works on a fixed budget.",
    why="An assistant is only useful if it is fast, knows your context and can actually do things. Building it myself lets me control privacy, cost and exactly what it is allowed to do.",
    challenge=[
        "<b>Speed</b>: first words took ~4 s. Keeping a warm AI session and streaming sentence by sentence cut it to 1.2–1.8 s.",
        "<b>Cost</b>: each reply re-sent ~17,000 tokens. Now only the changes are sent (~300 tokens).",
        "<b>Memory limits</b> on a 4 GB GPU laptop: speech recognition loads only when RAM and VRAM allow, with automatic fallbacks.",
        "<b>Splitting the system</b>: the brain runs 24/7 on a Raspberry Pi, while voice, hearing and cameras stay on the laptop.",
        "<b>Security</b>: token-protected local API, phone app login with HMAC + Android Keystore + biometric unlock."
    ],
    contribution=[
        "Designed the whole architecture: background service, tool server (MCP), desktop window, Pi core / laptop body split.",
        "Built hearing (Whisper turbo on GPU, voice activity detection, custom wake word, hold-Alt push-to-talk) and offline voice (Kokoro TTS).",
        "Built tools: open and close apps (only when I ask), reminders, Telegram, camera look on demand, and a pan/tilt gimbal camera on ESP32 + MQTT.",
        "Built Quick Mode (Win+Shift+F, no window) and an Android chat app.",
        "Wrote a 37-check regression test suite so updates do not break her."
    ],
    tech="Large-language-model agents with tools, real-time speech, embedded devices and secure distributed services.",
    tech_tags=["Python", "Claude (Claude Code) + MCP tools", "faster-whisper", "Silero VAD", "Kokoro TTS (ONNX)", "InsightFace", "PySide6", "Raspberry Pi", "Tailscale", "ESP32 + MQTT", "Android (Kotlin)", "systemd"],
    value=["A private assistant that fits my real life and devices, at no extra running cost beyond a normal subscription.",
           "The camera is a tool used only when needed (~3,100 tokens per look), not a costly always-on stream."],
    result=["In daily use. First words in ~1.2–1.8 s, with 24/7 reminders and messages from the Pi.",
            "Gimbal camera scan finds an object with one AI call and centres it within 1°.",
            "Desktop window, Quick Mode, Telegram and an Android app all talk to the same assistant."],
    cover="01-fides.jpg",
    captions={"01-fides.jpg": "FIDES character art used in the app",
              "02-happy.jpg": "One of her emotion expressions",
              "03-listening.jpg": "Listening state",
              "04-orb.png": "Animated FIDES orb (phone lock screen)",
              "FIDES_orb_calm.mp4": "FIDES orb animation"}
))

P.append(dict(
    slug="alpha-whatsapp-bot", order=9, featured=True, category="agents", badge="Company product",
    title="ALPHA: WhatsApp AI Sales Assistant", short="ALPHA Sales Bot",
    tagline="An AI assistant that answers Alphatronic's electronics customers on WhatsApp, with live stock, quotations and a staff dashboard.",
    meta={"Period": "2026", "Status": "Live on company server", "Role": "Bot, dashboard, server, deployment"},
    stats=[{"value": "~1,000", "label": "tokens for the first filter step (vs ~22,000 full AI)"}, {"value": "37/37", "label": "tests passing on the server"},
           {"value": "24/7", "label": "replies"}],
    flow=["Customer WhatsApp message", "Known customer?", "Fixed answer for common questions", "AI checks the request", "Product search + stock", "Reply / quotation / staff hand-over"],
    problem="Alphatronic, an electronics shop, gets many WhatsApp questions about prices, stock and products, at all hours. Staff could not answer everyone quickly, and simple repeated questions took most of their time.",
    why="Fast, correct answers turn questions into sales. Staff time is better spent on real orders than on repeating opening hours and prices.",
    challenge=[
        "The bot must <b>never invent</b> prices or stock, so answers come from the live stock system and are checked before they are sent.",
        "Cost control: a cheap first-step filter (~1,000 tokens) handles greetings and common questions before the full AI (~22,000 tokens).",
        "Staff must be able to switch the AI off per chat and take over at any time.",
        "Moving the whole system from a Raspberry Pi to a Fedora server without losing data."
    ],
    contribution=[
        "Built the bot logic, the customer filter step (known or new customer, fixed replies, AI request check) and reply verification.",
        "Built the staff dashboard: chats, AI on/off per chat, rules, sales charts, quotation PDFs, with secure logins.",
        "Redesigned the dashboard as a modern animated interface with light and dark themes, without changing any content.",
        "Ran the server: pm2 process manager, watchdog, Cloudflare tunnel, backups and a branch-per-update GitHub workflow."
    ],
    chat={"name": "Alphatronic", "sub": "AI assistant", "messages": [
        {"from": "customer", "text": "Hi, do you have the XL4015 buck converter?"},
        {"from": "bot", "text": "Hi! Yes, the XL4015 5A buck converter is in stock. Would you like the price and a quotation?"},
        {"from": "customer", "text": "Yes, 3 pieces please"},
        {"from": "bot", "text": "Here is your quotation for 3 × XL4015 (PDF). Our team will confirm delivery shortly."},
        {"from": "note", "text": "Staff can switch the AI off for this chat at any time"}]},
    tech="Conversational AI with guard rails, business data integration, web dashboards and Linux operations.",
    tech_tags=["Python", "Claude API models (Haiku / Sonnet)", "WhatsApp (Kapso)", "SQLite", "HTML/CSS/JS dashboard", "PDF generation", "pm2", "Cloudflare Tunnel", "Fedora Linux"],
    value=["Customers get an answer in seconds, day or night.",
           "Staff keep full control, and every AI reply is checked against real data."],
    result=["Running live on the company server with the staff dashboard, filter layer and reply verification.",
            "The same base was reused for ACME AI and the Makini hotel bot."],
    cover=None
))

P.append(dict(
    slug="acme-ai", order=10, featured=False, category="agents", badge="Client project",
    title="ACME AI: Product Assistant for Acme Equipment (Singapore)", short="ACME AI",
    tagline="A copy of my ALPHA bot rebuilt for an equipment supplier in Singapore. It answers only from the company's own online shop.",
    meta={"Period": "Dec 2026", "Status": "Deployed on its own domain", "Role": "Adaptation, deployment"},
    stats=[{"value": "51", "label": "products read live from the shop"}, {"value": "SGD", "label": "local prices and time zone"}],
    flow=["Customer question", "Search acme.com.sg shop", "Match product", "Answer with price + link", "Machines → sales team"],
    problem="Acme Equipment in Singapore wanted the same kind of WhatsApp assistant, but they had no stock-system key. Product information had to come only from their public online shop.",
    why="It shows the ALPHA design can be moved to a new company, country and data source quickly.",
    challenge=["Reading products from the public shop feed and search, without any private API key.",
               "Large machines are not sold in the shop, so those questions must go to the sales team instead of being guessed.",
               "Separate server process, port, time zone (Singapore) and branding, running beside other bots."],
    contribution=["Adapted all ALPHA rules and features to Acme: prompt, green brand colours and logos, Singapore time.",
                  "Connected product search to the shop's public Store API (51 products, SGD).",
                  "Deployed it with its own process, tunnel, watchdog and password-protected dashboard."],
    tech="Multi-tenant style reuse of an AI bot, web data integration, deployment.",
    tech_tags=["Python", "Claude models", "WooCommerce Store API", "pm2", "Cloudflare Tunnel", "Fedora Linux"],
    chat={"name": "Acme Equipment", "sub": "AI assistant", "messages": [
        {"from": "customer", "text": "Do you sell grout pumps?"},
        {"from": "bot", "text": "Our grout machines are handled by our sales team. I have passed your request to them. Meanwhile, here are related accessories in our shop."}]},
    value=["A new company bot in days instead of weeks.", "Answers only from the client's real shop data."],
    result=["Deployed live on its own domain with a password-protected staff dashboard.",
            "WhatsApp number connection is being finalised with the client."],
    cover=None
))

P.append(dict(
    slug="makini-hotel-bot", order=11, featured=False, category="agents", badge="Client project",
    title="Makini: Hotel Management WhatsApp Bot", short="Makini Hotel Bot",
    tagline="A WhatsApp AI assistant and web dashboard for a hotel: guest chats, guest profiles and staff control.",
    meta={"Period": "Nov 2026 – now", "Status": "Steps 1–3 done · public domain", "Role": "Full stack, deployment"},
    stats=[{"value": "3", "label": "build steps delivered"}, {"value": "1", "label": "public domain with secure login"}],
    flow=["Guest WhatsApp message", "AI assistant (can be switched off per chat)", "Guest profile updated", "Staff dashboard"],
    problem="A hotel wanted guest questions on WhatsApp answered quickly and every guest's details kept in one place for staff.",
    why="Hotels get the same questions again and again. A good assistant improves guest experience and frees reception staff.",
    challenge=["Using the hotel's existing WhatsApp Business number with the AI at the same time (coexistence).",
               "Guest photos and profiles must stay private, behind a login.",
               "Building step by step with the client, each step on its own reviewed branch."],
    contribution=["Built the login page, the WhatsApp AI bot and the home + guest profile pages.",
                  "Deployed it on the server with a public domain through a new Cloudflare tunnel.",
                  "Followed a branch-per-update GitHub workflow with pull requests for review."],
    tech="AI chat integration, web app development, secure deployment.",
    tech_tags=["Python", "Claude models", "WhatsApp (Kapso)", "SQLite", "HTML/JS", "pm2", "Cloudflare Tunnel"],
    chat={"name": "Makini Hotel", "sub": "AI assistant", "messages": [
        {"from": "customer", "text": "Hello, what time is check-in?"},
        {"from": "bot", "text": "Welcome! Check-in is from 2 pm. Would you like me to note an early arrival for you?"}]},
    value=["Guests get answers instantly; staff see every guest's history in one place."],
    result=["Login, WhatsApp AI bot and guest profiles are live on a public domain. More steps follow with the client."],
    cover=None
))

# ---------------------------------------------------------------- EMBEDDED / PCB
P.append(dict(
    slug="alphaheater-pcb", order=12, featured=True, category="embedded", badge="PCB",
    related=[{"slug": "perfboard-planner", "label": "How I planned the first hand-built version", "text": "Perfboard Planner: my browser tool that laid out this heater circuit hole by hole on a 24×10 board before the PCB, with all 71 connections checked."}],
    title="AlphaHeater: 1500 W Water-Heater Controller PCB", short="AlphaHeater PCB",
    tagline="A mains heater controller that switches a 1000-1500 W element with a triac, with temperature control, a water-level safety cut-out and isolated drive.",
    meta={"Period": "Oct - Nov 2026", "Status": "V1.0 · in design review", "Role": "Schematic, PCB layout, BOM"},
    stats=[{"value": "1500 W", "label": "max heater load"}, {"value": "~6.5 A", "label": "triac current at 230 V"}, {"value": "3", "label": "status LEDs: heater, water, 5 V"}],
    flow=["230 V mains in", "Low-voltage 5 V supply", "NTC temperature + set-point", "Water probe check", "LM393 comparator logic", "MOC3020 optotriac", "BTA16 triac -> heater"],
    problem="A water heater must keep the water at a set temperature and must never heat when there is no water, because a dry element burns out or becomes dangerous. A simple, low-cost controller board was needed for Alphatronic's heater products.",
    why="Ready-made controllers are expensive or hard to repair. An own board gives exact features (set-point knob, water cut-out, status LEDs), low cost and parts that are easy to buy locally.",
    challenge=[
        "<b>Mains safety</b>: the 230 V side (live, neutral, triac) must be kept apart from the 5 V control side with enough clearance and creepage. The optotriac gives galvanic isolation for the triac drive.",
        "<b>Current</b>: at 1500 W the triac carries about 6.5 A, so the L-in -> triac -> L-out copper path and the heatsink were sized for it.",
        "<b>Simple, reliable logic</b> without a microcontroller: an LM393 comparator compares the NTC voltage with the set-point, and an NE555 + BC547 handle timing and drive.",
        "Protection decisions: fuse / MOV on the mains input, and whether the triac needs a snubber for this load."
    ],
    contribution=[
        "Designed the full schematic: MB2S bridge + zener 5 V supply, NTC and water-probe inputs, LM393 comparators, NE555 timer, MOC3020M optotriac and BTA16-800SW triac.",
        "Laid out the double-sided PCB with the high-voltage area separated from the low-voltage area and wide mains traces.",
        "Prepared the LCSC BOM and the interactive BOM, and set up the GitHub repo with automatic ERC/DRC checks and pull-request reviews.",
        "Planned and checked the first hand-built version on perfboard (see the Perfboard Planner project)."
    ],
    tech="Mains power electronics, isolation, analog comparator design and PCB layout for safety.",
    tech_tags=["KiCad 10", "BTA16-800SW triac", "MOC3020M optotriac", "LM393", "NE555", "NTC sensing", "LCSC BOM", "GitHub + KiBot CI"],
    value=["Cheap, repairable controller with a built-in dry-run safety cut-out.", "Clear safety checklist taken from the datasheets before production."],
    result=["V1.0 schematic and PCB complete with BOM and interactive BOM; design review and prototype are next."],
    cover="01-3d-view.png",
    captions={"01-3d-view.png": "3D view of the AlphaHeater board", "02-top.png": "Top side", "03-bottom.png": "Bottom side: wide mains copper path", "05-assembly-view.png": "Assembly view (interactive BOM)"}
))

P.append(dict(
    slug="alphadrive-pcb", order=13, featured=False, category="embedded", badge="PCB",
    title="AlphaDrive: 25 A DC Motor Driver PCB", short="AlphaDrive PCB",
    tagline="A 12 V H-bridge motor driver for up to 25 A, with direction and enable control from a microcontroller and XT60 power connectors.",
    meta={"Period": "Nov 2026", "Status": "In design review", "Role": "Schematic, PCB layout, BOM"},
    stats=[{"value": "25 A", "label": "motor current"}, {"value": "35 V", "label": "max voltage rating"}, {"value": "4", "label": "IRFZ44N power MOSFETs"}],
    flow=["MCU signals: EN, IN_A, IN_B", "Gate drivers", "4-MOSFET H-bridge", "Motor forward / reverse / speed"],
    problem="Robots and machines need to drive DC motors forward and backward with speed control, at currents far above what small driver modules can handle.",
    why="Cheap motor-driver modules overheat or fail at high current. An own board can be sized for the real motor current and fitted to the product.",
    challenge=["High current paths: wide copper pours and XT60 connectors for 25 A.",
               "H-bridge safety: the two MOSFETs on one side must never turn on together (shoot-through), handled by the gate drivers and input logic.",
               "Heat: four TO-252 MOSFETs placed to spread heat over the board."],
    contribution=["Designed the H-bridge with four IRFZ44N MOSFETs and two SOIC-8 gate drivers, SS34 protection and 35 V bulk capacitors.",
                  "Added status LEDs for power, enable and both direction inputs, so faults are easy to see.",
                  "Laid out the board with XT60 power connectors and a 4-pin control header, and prepared the BOM."],
    tech="Power MOSFET H-bridge design, gate driving, high-current PCB layout.",
    tech_tags=["KiCad 10", "IRFZ44N MOSFET", "H-bridge", "Gate drivers", "XT60", "PCB thermal design"],
    value=["A strong, low-cost driver for robots, carts and actuators, controlled with three simple signals."],
    result=["Schematic, PCB and interactive BOM complete; prototype next."],
    cover="01-3d-view.png",
    captions={"01-3d-view.png": "3D view of AlphaDrive", "02-top.png": "Top side: four power MOSFETs", "03-bottom.png": "Bottom side", "05-assembly-view.png": "Assembly view (interactive BOM)"}
))

P.append(dict(
    slug="alphadrive-m-pcb", order=14, featured=False, category="embedded", badge="PCB",
    title="AlphaDrive-M: Manual Motor Speed Controller PCB", short="AlphaDrive-M PCB",
    tagline="A stand-alone 12 V PWM speed controller: turn the knob to set the motor speed, no microcontroller needed.",
    meta={"Period": "Nov 2026", "Status": "In design review", "Role": "Schematic, PCB layout, BOM"},
    stats=[{"value": "3", "label": "parallel IRFZ44N MOSFETs"}, {"value": "NE555", "label": "PWM generator"}, {"value": "0", "label": "code needed"}],
    flow=["12 V in (XT60)", "NE555 PWM oscillator", "Speed knob (100 kΩ)", "3 parallel MOSFETs", "Motor out (XT60)"],
    problem="Many machines (fans, pumps, conveyors) just need a simple, strong speed control with a knob, without programming a microcontroller.",
    why="A manual controller is the cheapest and most robust option for these jobs, and easy for any user to operate.",
    challenge=["Sharing current between three parallel MOSFETs evenly.",
               "Flyback protection for the motor with a dual Schottky diode.",
               "Choosing the 555 timing capacitors for a PWM frequency that runs the motor smoothly."],
    contribution=["Designed the NE555 PWM circuit with a 100 kΩ speed potentiometer, three parallel IRFZ44N MOSFETs and dual Schottky flyback protection.",
                  "Laid out the board with XT60 input/output, a screw terminal and wide copper for the motor current."],
    tech="Analog PWM design, power switching, high-current layout.",
    tech_tags=["KiCad 10", "NE555 PWM", "IRFZ44N MOSFET", "Schottky flyback", "XT60"],
    value=["Simple, strong and cheap: a speed control anyone can use."],
    result=["Schematic, PCB and interactive BOM complete; prototype next."],
    cover="01-3d-view.png",
    captions={"01-3d-view.png": "3D view of AlphaDrive-M", "02-top.png": "Top side", "03-bottom.png": "Bottom side", "05-assembly-view.png": "Assembly view (interactive BOM)"}
))

P.append(dict(
    slug="alphapowerac-pcb", order=15, featured=False, category="embedded", badge="PCB",
    title="AlphaPowerAC: Mains Triac Power Module PCB", short="AlphaPowerAC PCB",
    tagline="A small isolated AC power switch: a microcontroller turns mains loads on and off safely through an optotriac and a 16 A triac.",
    meta={"Period": "Nov 2026", "Status": "In design review", "Role": "Schematic, PCB layout, BOM"},
    stats=[{"value": "16 A", "label": "triac rating (BTA16)"}, {"value": "Isolated", "label": "optotriac drive"}],
    flow=["MCU control pin", "MOC3020M optotriac (isolation)", "BTA16 triac", "Mains load on / off"],
    problem="Microcontroller projects often need to switch mains loads (heaters, lamps, tracks), but the 3.3/5 V logic must be kept safely isolated from 230 V.",
    why="A reusable, isolated triac module saves redesigning the same safety-critical circuit for every product.",
    challenge=["Isolation and clearance between the control header and the mains terminals.",
               "Triac and terminal sizing for the load current.",
               "Clear status LEDs for power and load state."],
    contribution=["Designed the schematic (MOC3020M optotriac + BTA16-800SW triac, 5-pin control header, status LEDs) and the compact PCB with screw terminals."],
    tech="Mains switching and isolation design.",
    tech_tags=["KiCad 10", "BTA16-800SW triac", "MOC3020M optotriac", "Mains isolation"],
    value=["A safe, reusable building block for any product that switches AC power."],
    result=["Schematic and PCB complete; prototype next."],
    cover="01-3d-view.png",
    captions={"01-3d-view.png": "3D view of AlphaPowerAC", "02-top.png": "Top side", "03-bottom.png": "Bottom side"}
))

P.append(dict(
    slug="alphaflight-pcb", order=16, featured=True, category="embedded", badge="PCB",
    related=[{"slug": "alphaflight-drone", "label": "The flight controller I built for this board", "text": "AlphaFlight flight controller: my own firmware with a 1 kHz stabilisation loop, autotune, phone control over Wi-Fi and wireless updates."}],
    title="AlphaFlight Mini: ESP32-S3 Drone Flight Board", short="AlphaFlight Mini PCB",
    tagline="A complete micro-drone on one board: ESP32-S3, battery charging, power conversion, four motor drivers, USB-C and a kill switch.",
    meta={"Period": "Oct - Nov 2026", "Status": "V1.0 · in design", "Role": "Schematic, PCB layout, BOM"},
    stats=[{"value": "6", "label": "schematic sheets"}, {"value": "4", "label": "motor MOSFET drivers"}, {"value": "1S", "label": "LiPo with on-board charging"}],
    flow=["USB-C / 1S LiPo", "Charger + buck-boost", "ESP32-S3 (Wi-Fi)", "IMU sensors", "4 × AO3400A motor drivers", "4 motors (2 CW, 2 CCW)"],
    problem="My drone flight software needed a light, purpose-built board instead of a breadboard of modules: everything a small drone needs, on one PCB that is also the frame centre.",
    why="Fewer wires and modules mean less weight, fewer loose connections and a drone that is easier to build and repair.",
    challenge=["Fitting charger, power conversion, MCU, sensors and four motor drivers on a small octagon board.",
               "Keeping motor current noise away from the IMU and the ESP32 supply.",
               "Safety: 2 A fuse, ESD protection on USB, a hardware kill switch and status LEDs (power, health, charging, USB, kill)."],
    contribution=["Designed all 6 schematic sheets: power (charger, buck-boost, filtering), ESP32-S3, sensors, motor drivers (AO3400A + Schottky diodes) and USB-C.",
                  "Laid out the board with motor connectors marked CW / CCW at each corner and a labelled GPIO breakout.",
                  "Wrote the flight controller software that runs on it (see the linked AlphaFlight flight controller project)."],
    tech="Compact mixed-signal PCB design, battery power management, motor driving.",
    tech_tags=["KiCad 10", "ESP32-S3", "LiPo charging", "Buck-boost", "AO3400A MOSFET", "USB-C", "ESD protection"],
    value=["One board replaces a stack of modules: lighter, cleaner and cheaper."],
    result=["V1.0 schematic and layout complete with interactive BOM."],
    cover="01-3d-view.png",
    captions={"01-3d-view.png": "3D view of AlphaFlight Mini", "02-top.png": "Top side: ESP32-S3 and motor corners", "03-bottom.png": "Bottom side", "08-assembly-view.png": "Assembly view (interactive BOM)"}
))

P.append(dict(
    slug="alphalink-pcb", order=17, featured=False, category="embedded", badge="PCB",
    title="AlphaLink: ESP32 + 4G LTE IoT Module PCB", short="AlphaLink PCB",
    tagline="An ESP32 development board with a SIMCom A7670C 4G LTE modem, for IoT devices that must work where there is no Wi-Fi.",
    meta={"Period": "Oct 2026", "Status": "V1.0 · in design", "Role": "Schematic, PCB layout"},
    stats=[{"value": "4G", "label": "LTE Cat-1 (A7670C)"}, {"value": "2 A", "label": "modem burst current planned for"}],
    flow=["USB-C (CP2102N)", "Power: modem rail + 3.3 V", "ESP32 (Wi-Fi + BT)", "UART", "A7670C 4G modem + SIM", "Cloud"],
    problem="Many field devices (farms, vehicles, remote sensors) have no Wi-Fi. They need cellular data, SMS and calls, together with the ESP32's own Wi-Fi and Bluetooth.",
    why="A ready ESP32 + 4G board makes every future remote-IoT prototype faster to build.",
    challenge=["The modem draws short bursts of up to ~2 A while transmitting, so the supply and bulk capacitance were sized for it.",
               "Logic-level match between the modem UART and the ESP32 3.3 V I/O, and firmware control of PWRKEY / RESET.",
               "RF: 50 Ω antenna feed with ground-via fencing; ESD protection on the SIM and USB lines."],
    contribution=["Designed the schematic (ESP32, A7670C module, nano-SIM, CP2102N USB-UART, USB-C with fuse and ESD protection) and the board layout with full pin headers."],
    tech="RF and cellular module integration, power design for burst loads.",
    tech_tags=["KiCad 10", "ESP32", "SIMCom A7670C 4G", "CP2102N", "USB-C", "RF layout"],
    value=["Cellular connectivity for any ESP32 project, on one board."],
    result=["V1.0 schematic and layout complete; prototype next."],
    cover="01-3d-view.png",
    captions={"01-3d-view.png": "3D view of AlphaLink", "02-top.png": "Top side: ESP32 and 4G module", "03-bottom.png": "Bottom side"}
))

P.append(dict(
    slug="perfboard-planner", order=22, featured=False, category="tools",
    related=[{"slug": "alphaheater-pcb", "label": "The PCB this planning led to", "text": "AlphaHeater: the 1000–1500 W water-heater controller PCB I designed after building and checking the circuit on perfboard."}],
    title="Perfboard Planner + Water-Heater Controller Build", short="Perfboard Planner",
    tagline="A browser tool to plan perfboard circuits in front, bottom and 3D views, used to lay out a full mains water-heater controller.",
    meta={"Period": "Oct 2026", "Status": "Complete", "Role": "Tool design, layout, safety review"},
    stats=[{"value": "71/71", "label": "connections wired"}, {"value": "0", "label": "layout issues"}, {"value": "24×10", "label": "hole board"}],
    flow=["Schematic", "Place parts", "Auto route (annealing + grid)", "Check overlaps & links", "Build-step sheets"],
    problem="Hand-building a circuit on perfboard is error-prone: it is easy to miss a link, cross wires or not fit parts. There was no simple tool to plan it hole by hole.",
    why="Good planning makes the first build work and makes the board safe and tidy.",
    challenge=["Fitting 41 parts and 71 connections onto a small 24×10 board.",
               "Showing the bottom side mirrored correctly, with X-ray view of the parts above.",
               "Spotting electrical safety problems in the schematic."],
    contribution=["Built a single-file HTML tool: front, bottom and 3D views, planned links, overlap and link checks, build-step layers, image export.",
                  "Laid out the water-heater controller (the first hand-built version of the AlphaHeater board) with an automatic placer and router: all 71 links wired.",
                  "Found and reported safety problems: the non-isolated supply made the water probes live (suggested an isolated HLK-PM01 supply), and an unconnected LED net."],
    tech="Circuit layout, optimisation algorithms and electrical safety review.",
    tech_tags=["HTML / JavaScript", "Canvas + 3D", "Simulated annealing", "Grid routing", "Electronics safety"],
    value=["Plans that can be followed step by step at the bench.", "Safety problems caught before soldering."],
    result=["Water-heater controller fully planned: 71/71 links, 0 issues, with printable build sheets."],
    cover="01-planner.png",
    captions={"01-planner.png": "Perfboard Planner with the water-heater controller layout"}
))

P.append(dict(
    slug="windows-monitor-widget", order=20, featured=False, category="tools",
    title="Windows Real-Time Monitoring Widget", short="Monitor Widget",
    tagline="A small always-visible desktop widget that shows CPU, GPU, RAM, storage, network speed, temperatures and my ESP32 devices' status.",
    meta={"Period": "Jul 2026", "Status": "Complete · open source", "Role": "Design and development"},
    stats=[{"value": "8+", "label": "live readings"}, {"value": "1 s", "label": "refresh"}],
    flow=["Windows sensors (psutil, LibreHardwareMonitor)", "Ping ESP32 devices", "Widget on screen", "Sound alerts"],
    problem="I wanted to see my laptop's health (temperatures, RAM, disk, network) and whether my ESP32 devices are online, at a glance, without opening Task Manager.",
    why="When training AI models and running robots, overheating, full RAM or a lost device must be noticed immediately.",
    challenge=["Reading CPU and GPU temperatures on Windows needs LibreHardwareMonitor and administrator rights.",
               "Keeping the widget light and smooth while updating every second.",
               "Clear warnings: sound alerts for high RAM, full storage and a lost ESP32."],
    contribution=["Designed and built the widget UI and the monitoring logic.",
                  "Added ESP32 / static-IP device monitoring and sound alerts.",
                  "Published it with full setup instructions."],
    tech="Windows system APIs, real-time UI, networking.",
    tech_tags=["Python", "PySide6", "psutil", "LibreHardwareMonitor", "pygame audio"],
    value=["Problems are visible before they become failures."],
    result=["Working widget in daily use, shown on the taskbar area of my monitor."],
    cover="01-widget.jpg",
    captions={"01-widget.jpg": "The widget on my desktop: RAM, disks, network, uptime, CPU/GPU temperatures, ESP32 status",
              "02-widget-close.jpg": "Close-up",
              "screen_record.webm": "Widget running live"}
))

# ---------------------------------------------------------------- TOOLS & SYSTEMS
P.append(dict(
    slug="home-server-platform", order=21, featured=False, category="tools",
    title="Secure Home Server Platform", short="Home Servers",
    tagline="A Raspberry Pi, an Orange Pi and a Fedora server, reachable from anywhere but closed to the internet, running all my services.",
    meta={"Period": "Oct 2026 – now", "Status": "Running", "Role": "Linux admin, security, services"},
    stats=[{"value": "3", "label": "Linux servers"}, {"value": "0", "label": "open public ports on the Pis"}, {"value": "10+", "label": "services"}],
    flow=["Devices on Tailscale", "Hardened Linux", "systemd services", "Private web portals", "Public only via tunnels"],
    problem="My projects (AI assistant core, bots, counters, trackers) need to run 24/7 and be reachable from my phone anywhere, without exposing my home network.",
    why="Self-hosting is free and private, but only if it is secure.",
    challenge=["Password login and root login off, firewall deny-by-default, automatic security updates.",
               "Each service runs as its own user with its own settings file (mode 600).",
               "A weak power supply caused a reboot; found through under-voltage logs."],
    contribution=["Set up and hardened a Raspberry Pi 4, an Orange Pi 5 Pro and a Fedora server laptop.",
                  "Built private portal pages showing health, services, battery, network and temperatures.",
                  "Deployed services with systemd and pm2, with backups and watchdogs."],
    tech="Linux administration, network security, service deployment.",
    tech_tags=["Raspberry Pi OS", "Orange Pi", "Fedora", "Tailscale", "ufw", "systemd", "pm2", "Cloudflare Tunnel"],
    value=["24/7 services at almost zero cost, private by default."],
    result=["All my services run on these servers: FIDES core, bots, counters, Money, Stock Watch, Device Link and the gimbal camera page."],
    cover=None
))

P.append(dict(
    slug="money-tracker", order=23, featured=False, category="tools",
    title="Money: Private Project & Payment Tracker", short="Money Tracker",
    tagline="My private web app to track every project's promised price, every payment and what is still owed. (Screenshot uses demo data.)",
    meta={"Period": "Nov 2026", "Status": "In daily use", "Role": "Full stack"},
    stats=[{"value": "60", "label": "daily backups kept"}, {"value": "1", "label": "allowed user (me)"}],
    flow=["Projects + prices", "Payments", "Price-change history", "Charts + overdue flags", "PDF statements"],
    problem="With many client projects, it is easy to forget the agreed price or whether a client has paid in full.",
    why="Clear records protect both me and my clients.",
    challenge=["Money stored as whole cents to avoid rounding errors.",
               "Owner-only access through Tailscale identity; cross-site requests blocked.",
               "A smooth, animated, phone-friendly design without any external libraries."],
    contribution=["Built the backend (Python standard library + SQLite) and the full front end.",
                  "Added price-change history with reasons, overdue flags, 12-month charts, CSV/JSON export and PDF payment statements."],
    tech="Web app development, data integrity, security.",
    tech_tags=["Python", "SQLite", "Vanilla JavaScript", "CSS animations", "Raspberry Pi", "Tailscale"],
    value=["Never lose track of a payment."],
    result=["In daily use on my Raspberry Pi. The screenshot below uses invented demo projects, not real values."],
    cover="01-dashboard-demo.png",
    captions={"01-dashboard-demo.png": "Dashboard (demo data only)"}
))

P.append(dict(
    slug="stock-watch", order=24, featured=False, category="tools",
    title="Stock Watch: Daily Shop Stock Checker", short="Stock Watch",
    tagline="Checks two online shops every day at 12:30 for the servo motors I need and messages me on Telegram.",
    meta={"Period": "Nov 2026", "Status": "Running daily", "Role": "Design and development"},
    stats=[{"value": "12:30", "label": "daily check"}, {"value": "~0 MB", "label": "extra packages (standard library only)"}],
    flow=["Timer 12:30", "Read shop pages", "In stock?", "Telegram message", "Web page + history"],
    problem="The servos for my robot were often out of stock in local shops, and checking by hand every day was easy to forget.",
    why="Being first to know when parts arrive keeps the robot project moving.",
    challenge=["The Orange Pi had little free storage, so only Python's standard library is used.",
               "A daily message is sent even when nothing changes, as proof the server is alive.",
               "Missed runs (device off) are run late automatically."],
    contribution=["Built the checker, the systemd timer and a private status page with Pi health, history and Check now."],
    tech="Web scraping, scheduling, notifications.",
    tech_tags=["Python (stdlib)", "systemd timers", "Telegram Bot API", "Orange Pi", "Tailscale"],
    value=["Saves daily manual checks and never misses a restock."],
    result=["Running every day; it reported the restock at Tronic.lk."],
    cover="01-stock-page.png",
    captions={"01-stock-page.png": "Status page (private details blurred)"}
))

P.append(dict(
    slug="device-link", order=25, featured=False, category="tools",
    title="Device Link: Secure Battery Sharing Between Devices", short="Device Link",
    tagline="My laptop and two phones share their battery levels every minute through my Pi, encrypted end to end, with an Android widget.",
    meta={"Period": "Nov 2026", "Status": "Running", "Role": "Protocol, server, Android app"},
    stats=[{"value": "28", "label": "protocol security checks"}, {"value": "AES-GCM", "label": "encryption"}],
    flow=["Device", "Signed + encrypted sync", "Pi server", "Other devices' status back", "Widget / laptop badge"],
    problem="I wanted to see the battery of my phones and laptop from any of them, including a phone that cannot run Tailscale.",
    why="A small but real secure-communication project: pairing, signing and encryption done properly.",
    challenge=["One phone has no VPN, so a minimal public door was needed that accepts only two request types.",
               "Pairing codes: 12 characters, 10 minutes, single use, 5 tries.",
               "Replay protection: HMAC signature over time, nonce and body hash, ±90 s window."],
    contribution=["Designed the protocol and built the Pi server, the Android app with home-screen widget, and the laptop badge."],
    tech="Applied cryptography, Android development, secure server design.",
    tech_tags=["Python", "AES-GCM + HMAC", "Android (Kotlin)", "Tailscale Funnel", "systemd"],
    value=["A clean example of secure device pairing and messaging."],
    result=["All three devices paired and syncing; the server keeps only the latest status."],
    cover=None
))

P.append(dict(
    slug="ram-guard", order=26, featured=False, category="tools",
    title="RAM Guard: Smart Memory Helper for Windows", short="RAM Guard",
    tagline="Shows which background apps use the most memory when RAM passes 80%, and fully closes apps I installed once I close their window.",
    meta={"Period": "Nov 2026", "Status": "In daily use", "Role": "Design and development"},
    stats=[{"value": "~20 MB", "label": "own memory use"}, {"value": "80%", "label": "alert level"}],
    flow=["Watch memory", "Classify apps (system / vendor / user)", "Panel at 80%", "Auto-close hidden user apps"],
    problem="Many apps keep running in the background after their window is closed and fill the laptop's 16 GB RAM, which slows AI training.",
    why="More free RAM means faster training and fewer crashes, without killing important system processes.",
    challenge=["Never touching Windows, drivers or vendor tools automatically: only apps I installed.",
               "Grouping child processes under their main app.",
               "Staying tiny itself (~20 MB, ~1% of one core)."],
    contribution=["Built the whole tool with rules for system, protected, vendor and user apps, a small window and a top-right panel."],
    tech="Windows process management and safe automation.",
    tech_tags=["Python", "psutil", "tkinter", "Win32 (ctypes)"],
    value=["Keeps the laptop responsive during heavy work."],
    result=["Runs at start-up every day."],
    cover=None
))

P.append(dict(
    slug="autoyes", order=27, featured=False, category="tools",
    title="AutoYes: Lightweight Screen Automation", short="AutoYes",
    tagline="Watches the screen and clicks one specific confirmation button when it appears, using template matching in only ~32 MB of memory.",
    meta={"Period": "Nov 2026", "Status": "Complete", "Role": "Design and development"},
    stats=[{"value": "~32 MB", "label": "memory (vs ~640 MB before tuning)"}, {"value": "2×", "label": "matching scans before any click"}],
    flow=["Capture screen (GDI)", "Find the blue bar", "Match the text template", "2 matches in a row", "Click + restore mouse"],
    problem="Long unattended jobs stopped and waited for one routine confirmation click.",
    why="A tiny, safe automation saves hours of waiting, without heavy AI models.",
    challenge=["Must click only the exact button, never other dialogs: template score 0.80 pass mark (real ~1.0, other buttons ≤0.48).",
               "Works at 80–150% display scale on 4 monitors.",
               "Cutting memory from ~640 MB to ~32 MB by limiting math-library threads."],
    contribution=["Built the detection, the safety rules (2 matching scans, 3 s wait, restore mouse) and the app icon."],
    tech="Image template matching and Windows automation.",
    tech_tags=["Python", "NumPy", "Win32 GDI (ctypes)"],
    value=["Shows that a simple, well-tuned method can beat a heavy AI model for a narrow job."],
    result=["Works reliably across monitors and scales with very low memory."],
    cover=None
))

P.append(dict(
    slug="spellflow", order=28, featured=False, category="tools",
    title="SpellFlow: Offline Spelling Assistant", short="SpellFlow",
    tagline="Checks each word as you type in any Windows app and shows a small coloured label under the word. Fully offline, about 28 MB.",
    meta={"Period": "Nov 2026", "Status": "Layer 1 done", "Role": "Design and development"},
    stats=[{"value": "0.27 ms", "label": "per word check"}, {"value": "~28 MB", "label": "memory"}],
    flow=["Keyboard (watch only)", "Current word", "Windows spell API", "Find word on screen (UIA / MSAA / caret)", "Label under the word"],
    problem="English is my second language. I wanted spelling help in every app (chat, browser, code editor) without sending my typing to the cloud.",
    why="Private, offline help that works everywhere.",
    challenge=["Finding the exact screen position of the word in very different apps (Notepad, Chrome, Electron editors).",
               "Never blocking or changing keystrokes.",
               "Using no extra packages, to stay tiny."],
    contribution=["Built layer 1 (word detection and label) with pure Windows APIs; the next layers (suggestions) are planned."],
    tech="Windows accessibility APIs and low-level input handling.",
    tech_tags=["Python", "ctypes", "Windows Spell Checking API", "UI Automation / MSAA", "Layered windows"],
    value=["Private spelling help everywhere, at almost no memory cost."],
    result=["Layer 1 works end to end in Notepad; other apps are being confirmed."],
    cover=None
))


def main():
    for p in P:
        d = ROOT / "projects" / p["slug"]
        (d / "images").mkdir(parents=True, exist_ok=True)
        (d / "videos").mkdir(parents=True, exist_ok=True)
        data = {k: v for k, v in p.items() if k != "slug" and v is not None}
        (d / "project.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(len(P), "project.json files written")


if __name__ == "__main__":
    main()
