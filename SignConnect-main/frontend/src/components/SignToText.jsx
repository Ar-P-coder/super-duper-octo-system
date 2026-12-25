
import {
  Camera,
  CameraOff,
  Hand,
  Volume2,
  RotateCcw,
  Trash2,
  Clock3,
  Info,
  Sparkles,
} from "lucide-react";

import CameraPreview from "./CameraPreview";

function SignToText() {
  return (
    <div className="space-y-8">

      {/* Page introduction */}
      <section>
        <div className="flex items-center gap-2 text-sm font-medium text-teal-700">
          <Hand size={18} />
          ISL COMMUNICATION
        </div>

        <h1 className="mt-2 text-2xl font-bold text-slate-900 sm:text-3xl">
          Sign to Text & Speech
        </h1>

        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">
          Use your camera to capture Indian Sign Language gestures
          and convert recognised signs into text and speech.
        </p>
      </section>

      {/* Development notice */}
      <div className="flex gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4">
        <Info className="mt-0.5 shrink-0 text-amber-600" size={20} />

        <div>
          <p className="text-sm font-semibold text-amber-900">
            Recognition system under development
          </p>
          <p className="mt-1 text-xs leading-5 text-amber-800">
            Camera recognition and ISL prediction will be connected
            after the landmark extraction and recognition model
            are implemented.
          </p>
        </div>
      </div>

      {/* Main workspace */}
      <div className="grid gap-6 xl:grid-cols-5">

        {/* Camera section */}
        <section className="space-y-4 xl:col-span-3">

          <div className="flex items-center justify-between">
            <h2 className="font-bold text-slate-900">
              Camera input
            </h2>

            <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-500">
              Not connected
            </span>
          </div>

          <div className="flex min-h-[340px] flex-col items-center justify-center rounded-2xl border border-slate-200 bg-slate-900 p-6 text-center">

            <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-white/10 text-teal-300">
              <Camera size={38} />
            </div>

            <h3 className="mt-5 text-lg font-semibold text-white">
              Camera preview
            </h3>

            <p className="mt-2 max-w-sm text-sm leading-6 text-slate-400">
              Your webcam preview will appear here when
              camera integration is implemented.
            </p>

            <div className="mt-6 flex items-center gap-2 rounded-lg bg-white/10 px-4 py-2 text-xs text-slate-300">
              <CameraOff size={16} />
              Camera integration pending
            </div>
          </div>

          {/* Camera Preview */}
          <CameraPreview />

        </section>

        {/* Recognition result section */}
        <section className="space-y-4 xl:col-span-2">

          <h2 className="font-bold text-slate-900">
            Recognition result
          </h2>

          <div className="rounded-2xl border border-slate-200 bg-white p-5">

            <div className="flex items-center justify-between">
              <span className="text-sm font-semibold text-slate-700">
                Detected text
              </span>

              <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-700">
                Waiting for input
              </span>
            </div>

            <div className="mt-5 flex min-h-36 items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 p-5 text-center">
              <div>
                <Sparkles className="mx-auto text-slate-300" size={28} />
                <p className="mt-3 text-sm text-slate-400">
                  Recognised text will appear here.
                </p>
              </div>
            </div>

            {/* Confidence */}
            <div className="mt-5">
              <div className="flex justify-between text-sm">
                <span className="font-medium text-slate-600">
                  Recognition confidence
                </span>
                <span className="text-slate-400">
                  Not available
                </span>
              </div>

              <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-100">
                <div className="h-full w-0 rounded-full bg-teal-600" />
              </div>
            </div>

            {/* Speech button */}
            <button
              disabled
              title="Speech output will be enabled after recognition is implemented"
              className="mt-6 flex w-full cursor-not-allowed items-center justify-center gap-2 rounded-xl bg-teal-100 px-4 py-3 text-sm font-semibold text-teal-400"
            >
              <Volume2 size={18} />
              Speak recognised text
            </button>

          </div>

          {/* Recognition information */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <h3 className="font-semibold text-slate-800">
              How it works
            </h3>

            <div className="mt-4 space-y-4">

              <div className="flex gap-3">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-teal-50 text-sm font-bold text-teal-700">
                  1
                </span>
                <div>
                  <p className="text-sm font-medium text-slate-700">
                    Capture gesture
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Camera captures hand movements.
                  </p>
                </div>
              </div>

              <div className="flex gap-3">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-sm font-bold text-blue-700">
                  2
                </span>
                <div>
                  <p className="text-sm font-medium text-slate-700">
                    Extract landmarks
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Extract hand and body keypoints.
                  </p>
                </div>
              </div>

              <div className="flex gap-3">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-violet-50 text-sm font-bold text-violet-700">
                  3
                </span>
                <div>
                  <p className="text-sm font-medium text-slate-700">
                    Recognise sign
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Compare extracted features with the trained model.
                  </p>
                </div>
              </div>

            </div>
          </div>

        </section>
      </div>

      {/* Recent predictions */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5">

        <div className="flex items-center justify-between">
          <div>
            <h2 className="font-bold text-slate-900">
              Recent predictions
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Your recent recognised signs will appear here.
            </p>
          </div>

          <button
            disabled
            className="flex cursor-not-allowed items-center gap-2 text-xs font-medium text-slate-400"
          >
            <Trash2 size={15} />
            Clear history
          </button>
        </div>

        <div className="flex flex-col items-center justify-center py-10 text-center">
          <Clock3 size={28} className="text-slate-300" />
          <p className="mt-3 text-sm font-medium text-slate-600">
            No predictions yet
          </p>
          <p className="mt-1 text-xs text-slate-400">
            Recognised signs will be listed here.
          </p>
        </div>

      </section>

    </div>
  );
}

export default SignToText;
