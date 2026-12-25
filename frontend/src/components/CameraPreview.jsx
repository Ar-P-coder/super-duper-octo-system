
import { useEffect, useRef, useState } from "react";
import { Camera, CameraOff } from "lucide-react";

function CameraPreview() {
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  const [status, setStatus] = useState("idle");
  const [error, setError] = useState("");

  async function startCamera() {
    setError("");

    if (!navigator.mediaDevices?.getUserMedia) {
      setError(
        "Camera access is unavailable. Open SignConnect using localhost in a supported browser."
      );
      setStatus("error");
      return;
    }

    try {
      setStatus("loading");

      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user" },
        audio: false,
      });

      streamRef.current = stream;

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }

      setStatus("active");
    } catch (err) {
      console.error("Camera error:", err);

      if (err.name === "NotAllowedError") {
        setError("Camera permission was denied. Allow camera access in your browser settings.");
      } else if (err.name === "NotFoundError") {
        setError("No camera was found on this device.");
      } else if (err.name === "NotReadableError") {
        setError("The camera may be in use by another application. Close it and try again.");
      } else {
        setError("Unable to start the camera. Please try again.");
      }

      stopCamera();
      setStatus("error");
    }
  }

  function stopCamera() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }

    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }

    setStatus("idle");
  }

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  return (
    <div className="w-full space-y-4">
      <div className="relative flex min-h-[300px] items-center justify-center overflow-hidden rounded-2xl bg-slate-950">

        <video
          ref={videoRef}
          autoPlay
          muted
          playsInline
          className={`h-full max-h-[420px] w-full object-cover ${
            status === "active" ? "block" : "hidden"
          }`}
        />

        {status !== "active" && (
          <div className="flex flex-col items-center gap-3 px-6 text-center text-white">
            {status === "error" ? (
              <CameraOff size={42} className="text-red-400" />
            ) : (
              <Camera size={42} className="text-teal-400" />
            )}

            <p className="text-sm text-slate-300">
              {status === "loading"
                ? "Starting camera..."
                : status === "error"
                ? "Camera unavailable"
                : "Camera is currently off"}
            </p>
          </div>
        )}

        {status === "active" && (
          <span className="absolute left-4 top-4 rounded-full bg-red-500 px-3 py-1 text-xs font-semibold text-white">
            LIVE
          </span>
        )}
      </div>

      {error && (
        <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </p>
      )}

      <div className="flex flex-wrap gap-3">
        {status !== "active" ? (
          <button
            onClick={startCamera}
            disabled={status === "loading"}
            className="rounded-xl bg-teal-600 px-5 py-3 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-50"
          >
            {status === "loading" ? "Starting..." : "Start Camera"}
          </button>
        ) : (
          <button
            onClick={stopCamera}
            className="rounded-xl bg-red-600 px-5 py-3 text-sm font-semibold text-white hover:bg-red-700"
          >
            Stop Camera
          </button>
        )}
      </div>
    </div>
  );
}

export default CameraPreview;
