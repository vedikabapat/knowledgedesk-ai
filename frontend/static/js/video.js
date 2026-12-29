
const API_URL = "/api/v1/videos";
document.addEventListener("DOMContentLoaded", () => {

    

    const token = localStorage.getItem("access_token");

    const videoUploadForm = document.getElementById("videoUploadForm");
    const videoUrlForm = document.getElementById("videoUrlForm");
    const videoList = document.getElementById("videoList");
    const videoMessage = document.getElementById("videoMessage");
    const refreshVideos = document.getElementById("refreshVideos");

    if (!token) {
        window.location.href = "/login";
        return;
    }

    // Common API request helper
    async function apiRequest(url, options = {}) {

        const headers = {
            Authorization: `Bearer ${token}`,
            ...options.headers
        };

        const response = await fetch(url, {
            ...options,
            headers
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong");
        }

        return data;
    }


    // Show success/error messages
    function showMessage(message, type = "success") {

        videoMessage.className = `alert alert-${type}`;
        videoMessage.textContent = message;
        videoMessage.style.display = "block";
    }


    // Format duration
    function formatDuration(seconds) {

        if (seconds === null || seconds === undefined) {
            return "Unknown duration";
        }

        const totalSeconds = Math.floor(seconds);

        const minutes = Math.floor(totalSeconds / 60);
        const remainingSeconds = totalSeconds % 60;

        return `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;
    }


    // Status badge
    


    // Upload video
    videoUploadForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const fileInput = document.getElementById("videoFile");
        const file = fileInput.files[0];

        if (!file) {
            showMessage("Please select a video.", "danger");
            return;
        }

        const formData = new FormData();

        formData.append("file", file);

        const button = document.getElementById("uploadVideoBtn");

        try {

            button.disabled = true;
            button.textContent = "Uploading...";

            const result = await apiRequest(
                `${API_URL}/upload`,
                {
                    method: "POST",
                    body: formData
                }
            );

            showMessage(
                "Video uploaded successfully. You can now process it."
            );

            videoUploadForm.reset();

            await loadVideos();

        } catch (error) {

            showMessage(error.message, "danger");

        } finally {

            button.disabled = false;
            button.innerHTML = `
                <i class="bi bi-cloud-upload"></i>
                Upload Video
            `;
        }

    });


    // Import video URL
    videoUrlForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const url = document.getElementById("videoUrl").value.trim();
        const videoTitle = document.getElementById("video_name").value;
        const button = document.getElementById("importVideoBtn");

        try {

            button.disabled = true;
            button.textContent = "Importing...";

            await apiRequest(
                `${API_URL}/from-url`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        url: url,
                        title: videoTitle
                    })
                }
            );

            showMessage("Video URL imported successfully.");

            videoUrlForm.reset();

            await loadVideos();

        } catch (error) {

            showMessage(error.message, "danger");

        } finally {

            button.disabled = false;
            button.innerHTML = `
                <i class="bi bi-link"></i>
                Import Video
            `;
        }

    });


    // Load videos
    async function loadVideos() {

    videoList.innerHTML = `
        <p class="text-muted">Loading videos...</p>
    `;

    try {

        const videos = await apiRequest(API_URL + "/");

        if (videos.length === 0) {

            videoList.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="bi bi-camera-video fs-1"></i>
                    <p class="mt-2">No videos uploaded yet.</p>
                </div>
            `;

            return;
        }

        videoList.innerHTML = "";

        videos.forEach(video => {

            const row = document.createElement("div");

            row.className =
                "border-bottom py-3 d-flex flex-wrap justify-content-between align-items-center gap-3";

            const details = document.createElement("div");

            details.className = "flex-grow-1";

            const title = document.createElement("h6");

            title.className = "mb-1";
            title.textContent = video.title || video.filename;

            const info = document.createElement("small");

            info.className = "text-muted d-block";

            info.textContent =
                `${video.source_type === "video_url" ? "Video URL" : "Uploaded video"} · ${formatDuration(video.duration)}`;

            details.appendChild(title);
            details.appendChild(info);

            // Normalize API status field
            const currentStatus =
                video.processing_status || video.status || "pending";

            // Status badge
            const status = document.createElement("div");

            status.id = `video-status-${video.id}`;
            status.innerHTML = getStatusBadge(currentStatus);

            // Progress section
            const progressContainer = document.createElement("div");

            progressContainer.id = `video-progress-${video.id}`;

            progressContainer.className = "mt-2";
            progressContainer.style.width = "100%";
            progressContainer.style.maxWidth = "450px";

            const progressHeader = document.createElement("div");

            progressHeader.className =
                "d-flex justify-content-between mb-1";

            const progressMessage = document.createElement("small");

            progressMessage.id =
                `video-progress-message-${video.id}`;

            progressMessage.className = "text-muted";

            const progressText = document.createElement("small");

            progressText.id =
                `video-progress-text-${video.id}`;

            progressText.className = "fw-semibold";

            progressHeader.appendChild(progressMessage);
            progressHeader.appendChild(progressText);

            const progressTrack = document.createElement("div");

            progressTrack.className = "progress";
            progressTrack.style.height = "10px";

            const progressBar = document.createElement("div");

            progressBar.id = `video-progress-bar-${video.id}`;

            progressBar.className = "progress-bar";
            progressBar.role = "progressbar";

            progressTrack.appendChild(progressBar);

            progressContainer.appendChild(progressHeader);
            progressContainer.appendChild(progressTrack);

            details.appendChild(progressContainer);

            // Action buttons
            const actions = document.createElement("div");

            actions.className = "d-flex gap-2 flex-wrap";

            if (
                currentStatus === "pending" ||
                currentStatus === "failed"
            ) {

                const processButton = document.createElement("button");

                processButton.className = "btn btn-sm btn-primary";
                processButton.textContent = "Process";

                processButton.addEventListener("click", () => {
                    processVideo(video.id);
                });

                actions.appendChild(processButton);
            }

            if (currentStatus === "completed") {

                const transcriptButton = document.createElement("button");

                transcriptButton.className =
                    "btn btn-sm btn-outline-secondary";

                transcriptButton.textContent = "Transcript";

                transcriptButton.addEventListener("click", () => {
                    viewTranscript(video.id);
                });

                actions.appendChild(transcriptButton);

                const askButton = document.createElement("a");

                askButton.className = "btn btn-sm btn-success";
                askButton.textContent = "Ask AI";

                askButton.href =
                    `/videochat?document_id=${encodeURIComponent(video.id)}`;

                actions.appendChild(askButton);
            }

            row.appendChild(details);
            row.appendChild(status);
            row.appendChild(actions);

            videoList.appendChild(row);

            // Show initial progress
            updateVideoRowProgress(video.id, currentStatus);

            // Resume monitoring active videos after page refresh
            if (
                ["transcribing", "transcribed", "indexing"].includes(
                    currentStatus
                )
            ) {
                processVideo(video.id, true);
            }

        });

    } catch (error) {

        videoList.textContent = error.message;

    }
}


    // Process video
    const activeVideoProcesses = new Set();

async function processVideo(videoId, resume = false) {

    if (activeVideoProcesses.has(videoId)) {
        return;
    }

    activeVideoProcesses.add(videoId);

    try {

        let current;

        if (resume) {
            current = await getVideoStatus(videoId);
        } else {
            current = { processing_status: "pending" };
        }

        let currentStatus = current.processing_status;

        // STAGE 1: Start transcription if not already started
        if (
            currentStatus === "pending" ||
            currentStatus === "failed"
        ) {

            updateVideoRowProgress(videoId, "transcribing", 10);

            const response = await fetch(
                `${API_URL}/${videoId}/transcribe`,
                {
                    method: "POST",
                    headers: {
                        Authorization:
                            `Bearer ${localStorage.getItem("access_token")}`
                    }
                }
            );

            if (!response.ok) {
                throw new Error(await response.text());
            }

            currentStatus = "transcribing";
        }

        // STAGE 2: Wait for transcription
        if (currentStatus === "transcribing") {

            updateVideoRowProgress(videoId, "transcribing", 35);

            await waitForVideoStatus(videoId, "transcribed");

            currentStatus = "transcribed";
        }

        // STAGE 3: Start indexing
        if (currentStatus === "transcribed") {

            updateVideoRowProgress(videoId, "indexing", 70);

            const response = await fetch(
                `${API_URL}/${videoId}/index`,
                {
                    method: "POST",
                    headers: {
                        Authorization:
                            `Bearer ${localStorage.getItem("access_token")}`
                    }
                }
            );

            if (!response.ok) {
                throw new Error(await response.text());
            }

            currentStatus = "indexing";
        }

        // STAGE 4: Wait for indexing
        if (currentStatus === "indexing") {

            updateVideoRowProgress(videoId, "indexing", 90);

            await waitForVideoStatus(videoId, "completed");
        }

        // STAGE 5: Completed
        updateVideoRowProgress(videoId, "completed", 100);

        console.log(`Video ${videoId} processing completed.`);

        // Refresh row actions to show Transcript and Ask AI
        await loadVideos();

    } catch (error) {

        console.error(
            `Video ${videoId} processing error:`,
            error
        );

        updateVideoRowProgress(videoId, "failed", 0);

        // Show the error in the row
        const message = document.getElementById(
            `video-progress-message-${videoId}`
        );

        if (message) {
            message.textContent = error.message;
        }

    } finally {

        activeVideoProcesses.delete(videoId);

    }
}


    // View transcript
    async function viewTranscript(videoId) {

        try {

            const result = await apiRequest(
                `${API_URL}/${videoId}/transcript`
            );

            document.getElementById("transcriptContent").textContent =
                result.transcript || "No transcript available.";

            const modalElement =
                document.getElementById("transcriptModal");

            const modal =
                bootstrap.Modal.getOrCreateInstance(modalElement);

            modal.show();

        } catch (error) {

            showMessage(error.message, "danger");

        }

    }


    // Refresh button
    refreshVideos.addEventListener("click", loadVideos);


    // Initial load
    loadVideos();

});
const token = localStorage.getItem("access_token");

function showVideoStatus(message, progress) {
    const statusBox = document.getElementById(
        "videoProcessingStatus"
    );

    const statusMessage = document.getElementById(
        "videoProcessingMessage"
    );

    const progressBar = document.getElementById(
        "videoProcessingProgress"
    );

    statusBox.style.display = "block";
    statusMessage.textContent = message;
    progressBar.style.width = `${progress}%`;
}


function hideVideoStatus() {
    document.getElementById(
        "videoProcessingStatus"
    ).style.display = "none";
}


async function getVideoStatus(videoId) {

    const response = await fetch(
        `${API_URL}/status/${videoId}`,
        {
            headers: {
                Authorization:
                    `Bearer ${localStorage.getItem("access_token")}`
            }
        }
    );

    if (!response.ok) {
        throw new Error("Unable to fetch video status.");
    }

    return await response.json();
}


function delay(milliseconds) {
    return new Promise(resolve =>
        setTimeout(resolve, milliseconds)
    );
}


async function waitForVideoStatus(videoId, expectedStatus) {

    const maxAttempts = 600;

    for (let attempt = 0; attempt < maxAttempts; attempt++) {

        const result = await getVideoStatus(videoId);

        const status = result.processing_status;

        console.log(`Video ${videoId}: ${status}`);

        if (status === "failed") {
            throw new Error(
                `Video ${videoId} processing failed.`
            );
        }

        if (status === expectedStatus) {
            return result;
        }

        if (status === "transcribing") {
            const progress = Math.min(
                55,
                15 + Math.floor(attempt / 5)
            );

            updateVideoRowProgress(
                videoId,
                "transcribing",
                progress
            );
        }

        if (status === "transcribed") {
            updateVideoRowProgress(
                videoId,
                "transcribed",
                65
            );
        }

        if (status === "indexing") {
            updateVideoRowProgress(
                videoId,
                "indexing",
                90
            );
        }

        if (
            expectedStatus === "completed" &&
            status === "completed"
        ) {
            return result;
        }

        await delay(3000);
    }

    throw new Error("Video processing timed out.");
}

function getVideoProgress(status) {
    const progressMap = {
        pending: 0,
        transcribing: 35,
        transcribed: 65,
        indexing: 85,
        completed: 100,
        failed: 0
    };

    return progressMap[status] ?? 0;
}


function getProgressMessage(status) {
    const messages = {
        pending: "Waiting to process",
        transcribing: "Generating transcript...",
        transcribed: "Transcript generated",
        indexing: "Generating embeddings...",
        completed: "Ready for questions",
        failed: "Processing failed"
    };

    return messages[status] || "Unknown status";
}


function updateVideoRowProgress(videoId, status, progress = null) {

    const progressContainer = document.getElementById(
        `video-progress-${videoId}`
    );

    const progressBar = document.getElementById(
        `video-progress-bar-${videoId}`
    );

    const progressText = document.getElementById(
        `video-progress-text-${videoId}`
    );

    const progressMessage = document.getElementById(
        `video-progress-message-${videoId}`
    );

    const badge = document.getElementById(
        `video-status-${videoId}`
    );

    if (!progressContainer || !progressBar) {
        return;
    }

    const percentage = progress ?? getVideoProgress(status);

    progressContainer.style.display = "block";

    progressBar.style.width = `${percentage}%`;
    progressBar.textContent = `${percentage}%`;

    progressText.textContent = `${percentage}%`;
    progressMessage.textContent = getProgressMessage(status);

    progressBar.classList.remove(
        "bg-success",
        "bg-danger",
        "progress-bar-animated",
        "progress-bar-striped"
    );

    if (status === "completed") {
        progressBar.classList.add("bg-success");
    } else if (status === "failed") {
        progressBar.classList.add("bg-danger");
    } else {
        progressBar.classList.add(
            "progress-bar-striped",
            "progress-bar-animated"
        );
    }

    if (badge) {
        badge.innerHTML = getStatusBadge(status);
    }
}

function getStatusBadge(status) {

    const badges = {
        pending: "secondary",
        processing: "warning",
        completed: "success",
        failed: "danger"
    };

    const color = badges[status] || "secondary";

    return `
        <span class="badge bg-${color}">
            ${status}
        </span>
    `;
}