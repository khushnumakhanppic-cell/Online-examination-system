let stream = null;
let latestFace = null;

/* STEP 1: Webcam */
async function enableWebcam() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });

        const video = document.getElementById("video");
        video.srcObject = stream;

        document.getElementById("camMsg").innerText = "Webcam enabled";

        document.getElementById("step1").classList.add("completed");
        document.getElementById("step2").classList.add("active");

        document.getElementById("faceBtn").disabled = false;

        startFaceMesh();

    } catch {
        document.getElementById("camMsg").innerText = "Allow webcam!";
    }
}

/* FaceMesh */
function startFaceMesh() {
    const video = document.getElementById("video");

    const faceMesh = new FaceMesh({
        locateFile: file => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`
    });

    faceMesh.setOptions({
        maxNumFaces: 2,
        refineLandmarks: true
    });

    faceMesh.onResults(res => {
        latestFace = res;
    });

    const camera = new Camera(video, {
        onFrame: async () => {
            await faceMesh.send({ image: video });
        }
    });

    camera.start();
}

/* STEP 2: Face Verify */
function verifyFace() {
    const msg = document.getElementById("faceMsg");

    if (!latestFace || !latestFace.multiFaceLandmarks) {
        msg.innerText = "Face not detected";
        return;
    }

    if (latestFace.multiFaceLandmarks.length === 0) {
        msg.innerText = "Face not detected";
        return;
    }

    if (latestFace.multiFaceLandmarks.length > 1) {
        msg.innerText = "Multiple faces detected";
        return;
    }

    captureVerifiedFacePhoto();

    msg.style.color = "green";
    msg.innerText = "Face verified successfully";

    document.getElementById("step2").classList.add("completed");
    document.getElementById("step3").classList.add("active");

    document.getElementById("micBtn").disabled = false;
}

function captureVerifiedFacePhoto() {
    const video = document.getElementById("video");
    const canvas = document.getElementById("faceCanvas");
    const image = document.getElementById("verifiedFaceImage");

    const context = canvas.getContext("2d");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    const photoData = canvas.toDataURL("image/jpeg", 0.8);

    image.src = photoData;
    image.style.display = "block";
}

/* STEP 3: Microphone */
async function enableMic() {
    try {
        await navigator.mediaDevices.getUserMedia({ audio: true });

        document.getElementById("micMsg").innerText = "Microphone enabled";

        document.getElementById("step3").classList.add("completed");

        document.getElementById("startBtn").disabled = false;

    } catch {
        document.getElementById("micMsg").innerText = "Allow microphone!";
    }
}

/* FINAL */
async function startExam() {
    sessionStorage.setItem("verified_exam_" + examId, "yes");

    try {
        await document.documentElement.requestFullscreen();
    } catch (error) {
        console.log("Fullscreen error:", error);
    }

    window.location.href = examRoomUrl;
}