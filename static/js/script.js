let mediaStream = null;

function getCSRFToken() {
    let cookieValue = null;
    let cookies = document.cookie.split(";");

    for (let i = 0; i < cookies.length; i++) {
        let cookie = cookies[i].trim();

        if (cookie.startsWith("csrftoken=")) {
            cookieValue = cookie.substring("csrftoken=".length);
            break;
        }
    }

    return cookieValue;
}

function saveCheatingLog(eventType, description) {
    fetch("/proctoring/log-cheating/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCSRFToken()
        },
        body: JSON.stringify({
            exam_id: examId,
            event_type: eventType,
            description: description
        })
    })
    .then(response => response.json())
    .then(data => console.log("Cheating log saved:", data))
    .catch(error => console.log("Log error:", error));
}

async function startProctoring() {
    const message = document.getElementById("permissionMessage");

    try {
        mediaStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: true
        });

        document.getElementById("video").srcObject = mediaStream;
        document.getElementById("examVideo").srcObject = mediaStream;

        message.innerText = "";

        document.getElementById("permissionSection").style.display = "none";
        document.getElementById("examSection").style.display = "block";

        startTimer();
        startAudioDetection();
        startFaceDetection();

    } catch (error) {
        message.innerText = "Camera aur microphone allow karo warna exam start nahi hoga.";
        console.log(error);
    }
}

function startTimer() {
    let duration = examDuration * 60;
    let timerDisplay = document.getElementById("timer");

    let timer = setInterval(function () {
        let minutes = Math.floor(duration / 60);
        let seconds = duration % 60;

        seconds = seconds < 10 ? "0" + seconds : seconds;

        timerDisplay.innerText = minutes + ":" + seconds;

        if (duration <= 0) {
            clearInterval(timer);
            alert("Time over! Exam auto submit ho raha hai.");
            document.getElementById("examForm").submit();
        }

        duration--;
    }, 1000);
}

// Tab switch detection
document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
        alert("Warning! Tab switch detected.");
        saveCheatingLog("TAB_SWITCH", "Student switched tab or minimized exam window.");
    }
});

// Audio Detection
function startAudioDetection() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        saveCheatingLog("AUDIO_NOT_SUPPORTED", "Speech recognition browser me supported nahi hai.");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-IN";

    const examKeywords = [
        "answer",
        "question",
        "option",
        "python",
        "java",
        "html",
        "css",
        "django",
        "correct",
        "exam",
        "test",
        "cheating",
        "copy",
        "help"
    ];

    recognition.onresult = function (event) {
        let transcript = "";

        for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript.toLowerCase();
        }

        console.log("Detected speech:", transcript);

        for (let keyword of examKeywords) {
            if (transcript.includes(keyword)) {
                saveCheatingLog(
                    "AUDIO_CHEATING",
                    "Exam related speech detected: " + transcript
                );

                alert("Warning! Exam related audio detected.");
                break;
            }
        }
    };

    recognition.onerror = function (event) {
        console.log("Speech recognition error:", event.error);
    };

    recognition.onend = function () {
        recognition.start();
    };

    recognition.start();
}

// Face Detection
async function startFaceDetection() {
    const video = document.getElementById("examVideo");

    if (!("FaceDetector" in window)) {
        saveCheatingLog("FACE_DETECTION_NOT_SUPPORTED", "Browser FaceDetector API support nahi karta.");
        return;
    }

    const faceDetector = new FaceDetector({
        fastMode: true,
        maxDetectedFaces: 5
    });

    setInterval(async function () {
        try {
            const faces = await faceDetector.detect(video);

            if (faces.length === 0) {
                saveCheatingLog("NO_FACE", "No face detected in camera.");
            }

            if (faces.length > 1) {
                alert("Warning! Multiple faces detected.");
                saveCheatingLog("MULTIPLE_FACES", "More than one face detected in camera.");
            }

        } catch (error) {
            console.log("Face detection error:", error);
        }
    }, 5000);
}
async function startProctoring() {
    const message = document.getElementById("permissionMessage");

    try {
        mediaStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: true
        });

        document.getElementById("video").srcObject = mediaStream;
        document.getElementById("examVideo").srcObject = mediaStream;

        message.innerText = "Camera and microphone allowed. Now verify your face.";

        document.getElementById("faceCheckSection").style.display = "block";

    } catch (error) {
        message.innerText = "Camera aur microphone allow karo warna exam start nahi hoga.";
        console.log(error);
    }
}
async function verifyFaceBeforeExam() {
    const faceMessage = document.getElementById("faceMessage");
    const video = document.getElementById("video");

    if (!("FaceDetector" in window)) {
        faceMessage.innerText = "Face detection supported nahi hai. Chrome browser use karo.";
        saveCheatingLog("FACE_API_NOT_SUPPORTED", "FaceDetector API not supported before exam.");
        return;
    }

    try {
        const faceDetector = new FaceDetector({
            fastMode: true,
            maxDetectedFaces: 5
        });

        const faces = await faceDetector.detect(video);

        if (faces.length === 0) {
            faceMessage.innerText = "Face detect nahi hua. Please camera ke saamne clearly baitho.";
            saveCheatingLog("FACE_NOT_FOUND_BEFORE_EXAM", "Student face not detected before exam start.");
            return;
        }

        if (faces.length > 1) {
            faceMessage.innerText = "Multiple faces detected. Sirf student ka face hona chahiye.";
            saveCheatingLog("MULTIPLE_FACES_BEFORE_EXAM", "Multiple faces detected before exam start.");
            return;
        }

        faceMessage.style.color = "green";
        faceMessage.innerText = "Face verified successfully. Exam started.";

        document.getElementById("permissionSection").style.display = "none";
        document.getElementById("examSection").style.display = "block";

        startTimer();
        startAudioDetection();
        startFaceDetection();

    } catch (error) {
        faceMessage.innerText = "Face verification failed. Please try again.";
        console.log(error);
    }
}
function lockExam(reason) {
    saveCheatingLog("EXAM_LOCKED", reason);

    alert(reason);

    document.body.innerHTML = `
        <div style="padding:40px; text-align:center; font-family:Arial;">
            <h1 style="color:red;">Exam Locked</h1>
            <p>${reason}</p>
            <p>Your activity has been reported to the proctor.</p>
        </div>
    `;
}

document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
        saveCheatingLog("TAB_SWITCH", "Student switched tab or minimized the exam.");
        lockExam("Tab switching detected. Exam locked.");
    }
});

document.addEventListener("fullscreenchange", function () {
    if (!document.fullscreenElement) {
        saveCheatingLog("FULLSCREEN_EXIT", "Student exited fullscreen mode.");
        lockExam("Fullscreen exit detected. Exam locked.");
    }
});

window.addEventListener("blur", function () {
    saveCheatingLog("WINDOW_BLUR", "Student moved away from exam window.");
});

document.addEventListener("contextmenu", function (event) {
    event.preventDefault();
    saveCheatingLog("RIGHT_CLICK", "Right click attempted.");
});

document.addEventListener("copy", function (event) {
    event.preventDefault();
    saveCheatingLog("COPY_ATTEMPT", "Student tried to copy content.");
});

document.addEventListener("paste", function (event) {
    event.preventDefault();
    saveCheatingLog("PASTE_ATTEMPT", "Student tried to paste content.");
});

document.addEventListener("keydown", function (event) {
    if (
        event.key === "F12" ||
        (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === "i") ||
        (event.ctrlKey && event.key.toLowerCase() === "u") ||
        (event.altKey && event.key === "Tab")
    ) {
        event.preventDefault();
        saveCheatingLog("SHORTCUT_ATTEMPT", "Blocked shortcut attempted.");
        alert("Shortcut not allowed during exam.");
    }
});

let examStream = null;

async function startHiddenCameraRecording() {
    try {
        examStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: true
        });

        const video = document.getElementById("examVideo");
        video.srcObject = examStream;

        video.onloadedmetadata = function () {
            video.play();
            startSnapshotCapture();
        };

    } catch (error) {
        saveCheatingLog("CAMERA_MIC_OFF", "Camera or microphone permission missing during exam.");
        alert("Camera and microphone required during exam.");
    }
}

function startSnapshotCapture() {
    const video = document.getElementById("examVideo");
    const canvas = document.getElementById("snapshotCanvas");
    const context = canvas.getContext("2d");

    setInterval(function () {
        if (video.readyState === 4) {
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;

            context.drawImage(video, 0, 0, canvas.width, canvas.height);

            const imageData = canvas.toDataURL("image/jpeg", 0.5);

            console.log("Snapshot captured every second");

            saveSnapshot(imageData);
        }
    }, 1000);
}

function saveSnapshot(imageData) {
    fetch("/proctoring/save-snapshot/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCSRFToken()
        },
        body: JSON.stringify({
            exam_id: examId,
            image: imageData
        })
    })
    .then(response => response.json())
    .then(data => console.log("Snapshot saved:", data))
    .catch(error => console.log("Snapshot error:", error));
}
function startAudioSentenceAnalysis() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        saveCheatingLog("AUDIO_NOT_SUPPORTED", "Speech recognition not supported.");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = false;
    recognition.lang = "en-IN";

    recognition.onresult = function (event) {
        let text = event.results[event.results.length - 1][0].transcript;

        fetch("/proctoring/analyze-audio/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken()
            },
            body: JSON.stringify({
                exam_id: examId,
                text: text
            })
        })
        .then(response => response.json())
        .then(data => {
            console.log("Audio analysis:", data);

            if (data.is_exam_related) {
                alert("Exam related speech detected. This activity is reported.");
            }
        });
    };

    recognition.onend = function () {
        recognition.start();
    };

    recognition.start();
}


async function startHiddenCameraRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: true
        });

        const video = document.getElementById("examVideo");
        video.srcObject = stream;

        video.onloadedmetadata = function () {
            video.play();
            startSnapshotCapture();
        };

    } catch (error) {
        saveCheatingLog("CAMERA_MIC_OFF", "Camera or microphone missing during exam.");
    }
}

function startSnapshotCapture() {
    const video = document.getElementById("examVideo");
    const canvas = document.getElementById("snapshotCanvas");
    const context = canvas.getContext("2d");

    setInterval(function () {
        if (video.readyState === 4) {
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;

            context.drawImage(video, 0, 0, canvas.width, canvas.height);

            const imageData = canvas.toDataURL("image/jpeg", 0.5);

            fetch("/proctoring/save-snapshot/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCSRFToken()
                },
                body: JSON.stringify({
                    exam_id: examId,
                    image: imageData
                })
            });
        }
    }, 2000);
}

let examStarted = false;

function enterExamFullscreen() {
    document.documentElement.requestFullscreen()
        .then(() => {
            document.getElementById("fullscreenGate").style.display = "none";
            document.getElementById("examContent").style.display = "block";

            examStarted = true;

            startTimer();
            startHiddenCameraRecording();
            startAudioSentenceAnalysis();
        })
        .catch(() => {
            alert("Fullscreen allow karo. Exam fullscreen me hi chalega.");
        });
}

function autoSubmitExam(reason) {
    saveCheatingLog("AUTO_SUBMIT", reason);

    alert(reason + " Exam auto submit ho raha hai.");

    document.getElementById("examForm").submit();
}

document.addEventListener("visibilitychange", function () {
    if (examStarted && document.hidden) {
        tabSwitchCount++;

        saveCheatingLog(
            "TAB_SWITCH",
            "Tab switch detected. Count: " + tabSwitchCount
        );

        if (tabSwitchCount >= maxTabSwitchAllowed) {
            autoSubmitExam("Multiple tab switching detected.");
        } else {
            alert("Warning! Tab switching not allowed. Warning " + tabSwitchCount);
        }
    }
});

document.addEventListener("fullscreenchange", function () {
    if (examStarted && !document.fullscreenElement) {
        saveCheatingLog("FULLSCREEN_EXIT", "Student exited fullscreen mode.");
        autoSubmitExam("Fullscreen exit detected.");
    }
});

window.addEventListener("blur", function () {
    if (examStarted) {
        saveCheatingLog("WINDOW_BLUR", "Student moved away from exam window.");
    }
});

startHiddenCameraRecording();
startAudioSentenceAnalysis();